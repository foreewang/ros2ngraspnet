from setuptools import find_packages, setup

package_name = "grasp_executor"

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/grasp_executor.launch.py"]),
        ("share/" + package_name + "/config", ["config/executor.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="foreewang",
    maintainer_email="foreewang@todo.todo",
    description="Minimal grasp executor based on pymoveit2.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "executor_node = grasp_executor.executor_node:main",
        ],
    },
)