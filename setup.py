from setuptools import setup, find_packages

setup(
    name="multiagent-qa-system",
    version="1.0.0",
    description="Multi-Agent QA System with Agent-S and AndroidWorld Integration",
    author="Research Team",
    packages=find_packages(),
    install_requires=[
        "gui-agents>=0.2.4",
        "android-env",
        "streamlit>=1.32.0",
        "openai>=1.12.0",
        "anthropic>=0.18.0",
        "google-generativeai>=0.3.2",
        "pandas>=2.0.0",
        "numpy>=1.24.0",
        "matplotlib>=3.7.0",
        "seaborn>=0.12.0",
        "plotly>=5.17.0",
        "loguru>=0.7.0",
        "pydantic>=2.5.0",
        "python-dotenv>=1.0.0",
        "pytest>=7.4.0",
        "aiohttp>=3.9.0",
        "tenacity>=8.2.0"
    ],
    python_requires=">=3.11",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: Apache Software License",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
