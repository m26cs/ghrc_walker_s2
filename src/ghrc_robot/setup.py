from setuptools import setup
import os
from glob import glob

package_name = 'ghrc_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.py')),
        (os.path.join('share', package_name, 'urdf'), glob('urdf/*.urdf')),
        (os.path.join('share', package_name, 'usd'), glob('usd/*.usd')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='m12cs',
    maintainer_email='m12cs@todo.todo',
    description='GHRC 2026 Robot Package',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [],
    },
)
