from pathlib import Path

HYPEN_E_DOT = "-e ."


def get_requirements(file_path: str) -> list[str]:
    target = Path(file_path)
    if not target.is_absolute():
        target = Path(__file__).resolve().parent / target
    seen: set[str] = set()
    requirements: list[str] = []
    for raw_line in target.read_text(encoding="utf-8").splitlines():
        req = raw_line.strip()
        if not req or req.startswith("#") or req == HYPEN_E_DOT or req in seen:
            continue
        seen.add(req)
        requirements.append(req)
    return requirements


if __name__ == "__main__":
    from setuptools import find_packages, setup

    setup(
        name="mlproject",
        version="0.0.1",
        author="doducdat",
        author_email="doducdat642004@gmail.com",
        packages=find_packages(),
        install_requires=get_requirements("requirements.txt"),
    )
