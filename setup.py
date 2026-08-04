from setuptools import setup


def read_requirements():
    with open('requirements.txt') as f:
        return f.readlines()


setup(
    name='dkm_comp_xlsx',
    packages=['dkm_comp_xlsx'],
    description='Denkmal Python Compare Excel Sheets',
    version='1.1',
    url='https://github.com/michaeldenkmal/dkm-py-comp-xlsx',
    author='michael',
    author_email='michael@denkmal.at',
    keywords=['denkmal','excel','compare','diff'],
    install_requires=read_requirements()
    )