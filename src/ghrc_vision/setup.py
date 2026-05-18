from setuptools import setup

package_name = 'ghrc_vision'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='m12cs',
    maintainer_email='m12cs@todo.todo',
    description='GHRC Vision Package',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'robot_cameras = ghrc_vision.robot_cameras:main'
        ],
    },
)
