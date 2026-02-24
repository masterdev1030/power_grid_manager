from setuptools import setup, find_packages

setup(
    name="power-grid-manager",
    version="0.4.1",
    packages=find_packages(),
    install_requires=[
        "numpy>=1.24.0",
        "matplotlib>=3.7.0",
        "click>=8.1.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "gridctl=cli.app:main",
        ],
    },
    python_requires=">=3.10",
)
