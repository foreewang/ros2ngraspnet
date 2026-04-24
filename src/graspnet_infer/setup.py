from setuptools import find_packages, setup

package_name = "graspnet_infer"

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", [
            "launch/graspnet_infer.launch.py",
            "launch/mock_perception_publisher.launch.py",
        ]),
        ("share/" + package_name + "/config", ["config/graspnet.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="foreewang",
    maintainer_email="foreewang@todo.todo",
    description="Half-real graspnet infer package.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "infer_node = graspnet_infer.infer_node:main",
            "mock_perception_publisher = graspnet_infer.mock_perception_publisher:main",
        ],
    },
)