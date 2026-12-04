#결과 파일 저장

"""Write the raw image and the optional human-readable listing."""


def write_output(binary_path, listing_path, image, listing, layout):
    if listing_path is not None:
        rows = [*listing, "", "SYMBOLS"]
        for name, value in layout.symbols.items():
            visibility = " G" if name in layout.globals else ""
            rows.append(f"{name:<24} {value & 0xFFFFFFFF:08X} {layout.kinds[name]}{visibility}")
        listing_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    binary_path.write_bytes(image)
