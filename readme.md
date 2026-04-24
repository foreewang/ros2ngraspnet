已经形成并验证了这条链：

graspnet_infer(假) → /grasp_candidates → grasp_selector → /selected_grasp → grasp_executor_cpp → move_group → Panda 执行

第一，已经有了可运行的 ROS 2 项目骨架。
第二，已经验证了 MoveIt 2 执行层可用。
第三，已经把“候选抓取”和“最终执行目标”这两个接口分开了。
第四，已经有了后面替换为真实 GraspNet 的标准插槽：/grasp_candidates。