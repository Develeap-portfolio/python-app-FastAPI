from setuptools import setup, find_packages

setup(
    name="fastapi_redis_app",
    version='0.1.10',
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "fastapi",
        "uvicorn[standard]",
        "redis",
        "pydantic"
    ],
    entry_points={
        "console_scripts": [
            "run-app = main:app"
        ]
    },
)
