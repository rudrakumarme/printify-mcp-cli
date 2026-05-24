#!/usr/bin/env python3
"""
Setup configuration for Printify MCP & CLI
"""

from setuptools import setup, find_packages

with open("README_GITHUB.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="printify-mcp-cli",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Printify MCP Server & CLI for managing print-on-demand products",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/printify-mcp",
    license="MIT",
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Internet :: WWW/HTTP",
        "Topic :: Office/Business",
    ],
    python_requires=">=3.9",
    install_requires=[
        "httpx>=0.27.0",
        "requests>=2.31.0",
        "mcp>=1.0.0",
        "fastmcp>=0.1.5",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "tabulate>=0.9.0",
        "colorama>=0.4.6",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "black>=23.12.1",
            "flake8>=6.1.0",
        ],
        "local-ai": [
            "aiohttp>=3.9.3",
        ],
    },
    entry_points={
        "console_scripts": [
            "printify-cli=printify_cli:main",
            "printify-mcp=mcp_server_printify:main",
            "local-ai=local_ai_cli:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
)
