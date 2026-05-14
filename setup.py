"""
DockerCraft Setup Script
"""

from setuptools import setup, find_packages
import os

here = os.path.abspath(os.path.dirname(__file__))

with open(os.path.join(here, "README.md"), "r", encoding="utf-8") as f:
    long_description = f.read()

setup(
    name="dockercraft",
    version="1.0.0",
    author="DockerCraft Team",
    author_email="dockercraft@example.com",
    description="🐳 DockerCraft - Lightweight Terminal Docker Intelligent Management Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/gitstq/DockerCraft",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "dockercraft=dockercraft.core:main",
            "dcraft=dockercraft.core:main",
        ],
    },
    keywords="docker container management cli tui terminal devops",
    project_urls={
        "Bug Reports": "https://github.com/gitstq/DockerCraft/issues",
        "Source": "https://github.com/gitstq/DockerCraft",
    },
)
