import argparse

import numpy as np
from ase.thermochemistry import HarmonicThermo


def load_thermo(path):
    energies = np.loadtxt(path, comments="#", usecols=2, ndmin=1) / 1000
    positive = energies[energies > 0]
    if not positive.size:
        raise ValueError(f"{path}: 양의 진동수가 없습니다.")
    print(f"{path}: 양의 모드 {positive.size}개, 허수 {sum(energies < 0)}개 제외")
    return HarmonicThermo(vib_energies=positive, potentialenergy=0.0)


def main():
    parser = argparse.ArgumentParser(description="표면 진동 자유에너지를 계산합니다.")
    parser.add_argument("before", help="제거 전 진동수 파일")
    parser.add_argument("after", nargs="?", help="제거 후 진동수 파일")
    args = parser.parse_args()

    before = load_thermo(args.before)
    after = load_thermo(args.after) if args.after else None
    header = "T (°C)   F_vib 전 (eV)"
    if after is not None:
        header += "   F_vib 후 (eV)   ΔF_vib (eV)"
    print("\n" + header)

    for celsius in (100, 350, 450):
        kelvin = celsius + 273.15
        f_before = before.get_helmholtz_energy(kelvin, verbose=False)
        row = f"{celsius:>6}   {f_before:>13.6f}"
        if after is not None:
            f_after = after.get_helmholtz_energy(kelvin, verbose=False)
            row += f"   {f_after:>13.6f}   {f_after - f_before:>11.6f}"
        print(row)


if __name__ == "__main__":
    main()
