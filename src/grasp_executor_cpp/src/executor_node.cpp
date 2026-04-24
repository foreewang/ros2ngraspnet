#include <memory>
#include <string>

#include "geometry_msgs/msg/pose_stamped.hpp"
#include "moveit/move_group_interface/move_group_interface.h"
#include "rclcpp/rclcpp.hpp"

class GraspExecutorNode : public rclcpp::Node
{
public:
  explicit GraspExecutorNode(const rclcpp::NodeOptions & options)
  : Node("grasp_executor_cpp", options), busy_(false)
  {
    auto get_or_declare_string =
      [this](const std::string & name, const std::string & default_value) -> std::string
      {
        if (this->has_parameter(name)) {
          return this->get_parameter(name).as_string();
        }
        return this->declare_parameter<std::string>(name, default_value);
      };

    target_topic_ = get_or_declare_string("target_topic", "/selected_grasp");
    move_group_name_ = get_or_declare_string("move_group_name", "panda_arm");
    end_effector_link_ = get_or_declare_string("end_effector_link", "panda_link8");
    pose_reference_frame_ = get_or_declare_string("pose_reference_frame", "panda_link0");

    subscription_ = this->create_subscription<geometry_msgs::msg::PoseStamped>(
      target_topic_, 10,
      std::bind(&GraspExecutorNode::targetCallback, this, std::placeholders::_1));

    RCLCPP_INFO(this->get_logger(), "grasp_executor_cpp started.");
    RCLCPP_INFO(this->get_logger(), "target_topic = %s", target_topic_.c_str());
    RCLCPP_INFO(this->get_logger(), "move_group_name = %s", move_group_name_.c_str());
    RCLCPP_INFO(this->get_logger(), "end_effector_link = %s", end_effector_link_.c_str());
    RCLCPP_INFO(this->get_logger(), "pose_reference_frame = %s", pose_reference_frame_.c_str());
  }

  void initMoveGroup()
  {
    move_group_ =
      std::make_shared<moveit::planning_interface::MoveGroupInterface>(shared_from_this(), move_group_name_);

    move_group_->setPlanningTime(5.0);
    move_group_->setNumPlanningAttempts(5);
    move_group_->setMaxVelocityScalingFactor(0.2);
    move_group_->setMaxAccelerationScalingFactor(0.2);
    move_group_->setPoseReferenceFrame(pose_reference_frame_);
    move_group_->setEndEffectorLink(end_effector_link_);

    RCLCPP_INFO(this->get_logger(), "MoveGroupInterface initialized.");
  }

private:
  void targetCallback(const geometry_msgs::msg::PoseStamped::SharedPtr msg)
  {
    if (!move_group_) {
      RCLCPP_ERROR(this->get_logger(), "MoveGroupInterface is not initialized.");
      return;
    }

    if (busy_) {
      RCLCPP_WARN(this->get_logger(), "Executor is busy. Ignore current target.");
      return;
    }

    busy_ = true;

    RCLCPP_INFO(
      this->get_logger(),
      "Received goal: frame=%s, pos=(%.3f, %.3f, %.3f), quat=(%.3f, %.3f, %.3f, %.3f)",
      msg->header.frame_id.c_str(),
      msg->pose.position.x, msg->pose.position.y, msg->pose.position.z,
      msg->pose.orientation.x, msg->pose.orientation.y,
      msg->pose.orientation.z, msg->pose.orientation.w);

    move_group_->setPoseReferenceFrame(
      msg->header.frame_id.empty() ? pose_reference_frame_ : msg->header.frame_id);
    move_group_->setPoseTarget(msg->pose);

    moveit::planning_interface::MoveGroupInterface::Plan plan;
    const bool success =
      (move_group_->plan(plan) == moveit::core::MoveItErrorCode::SUCCESS);

    if (!success) {
      RCLCPP_ERROR(this->get_logger(), "Planning failed.");
      move_group_->clearPoseTargets();
      busy_ = false;
      return;
    }

    RCLCPP_INFO(this->get_logger(), "Planning succeeded. Executing...");
    const auto exec_result = move_group_->execute(plan);

    if (exec_result == moveit::core::MoveItErrorCode::SUCCESS) {
      RCLCPP_INFO(this->get_logger(), "Execution succeeded.");
    } else {
      RCLCPP_ERROR(this->get_logger(), "Execution failed.");
    }

    move_group_->clearPoseTargets();
    busy_ = false;
  }

  std::string target_topic_;
  std::string move_group_name_;
  std::string end_effector_link_;
  std::string pose_reference_frame_;

  bool busy_;
  rclcpp::Subscription<geometry_msgs::msg::PoseStamped>::SharedPtr subscription_;
  std::shared_ptr<moveit::planning_interface::MoveGroupInterface> move_group_;
};

int main(int argc, char * argv[])
{
  rclcpp::init(argc, argv);

  auto node = std::make_shared<GraspExecutorNode>(
    rclcpp::NodeOptions().automatically_declare_parameters_from_overrides(true));

  node->initMoveGroup();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}