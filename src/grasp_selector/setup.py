from setuptools import find_packages, setup

package_name = "grasp_selector"

setup(
    name=package_name,
    version="0.0.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),
        ("share/" + package_name, ["package.xml"]),
        ("share/" + package_name + "/launch", ["launch/grasp_selector.launch.py"]),
        ("share/" + package_name + "/config", ["config/selector.yaml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="foreewang",
    maintainer_email="foreewang@todo.todo",
    description="Dummy grasp selector for publishing selected grasp poses.",
    license="Apache-2.0",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "selector_node = grasp_selector.selector_node:main",
        ],
    },
)