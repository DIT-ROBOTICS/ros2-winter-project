from setuptools import setup

package_name = 'turtle_goals'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/bringup.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='DIT Robotics',
    maintainer_email='dit@example.com',
    description='Goal server, goal checker and bringup for the winter project',
    license='MIT',
    entry_points={
        'console_scripts': [
            'goal_server = turtle_goals.goal_server:main',
            'goal_checker = turtle_goals.goal_checker:main',
        ],
    },
)
