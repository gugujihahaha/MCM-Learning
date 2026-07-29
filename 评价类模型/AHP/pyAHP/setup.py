from setuptools import setup, find_packages

setup(
    name='pyAHP',
    version='0.1.2',
    packages=find_packages(),
    install_requires=[
        'numpy>=1.14.0',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0',
        ],
    },
    author='Abhinav Mishra',
    author_email='mishrabhinav96@gmail.com',
    description='Analytic Hierarchy Process solver',
    long_description=open('README.md', encoding='utf-8').read(),
    long_description_content_type='text/markdown',
    license='MIT',
    url='https://github.com/pyAHP/pyAHP',
    keywords='ahp analytic hierarchy process',
    python_requires='>=3.8',
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: Science/Research',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Scientific/Engineering :: Mathematics',
    ],
)
