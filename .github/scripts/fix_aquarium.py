import base64
import pathlib
import re


def pingpong_gif(raw: bytes, phase_shift: int) -> bytes:
    pos = 13
    if raw[10] & 0x80:
        pos += 3 * (1 << ((raw[10] & 7) + 1))

    header_parts = [raw[:pos]]
    frames = []
    pending_ext = bytearray()

    while pos < len(raw):
        b = raw[pos]
        if b == 0x3B:
            break
        if b == 0x21:
            label = raw[pos + 1]
            p = pos + 2
            while raw[p] != 0:
                p += 1 + raw[p]
            p += 1
            block = raw[pos:p]
            if label == 0xFF and not frames:
                header_parts.append(block)
            else:
                pending_ext.extend(block)
            pos = p
        elif b == 0x2C:
            p = pos + 10
            if raw[pos + 9] & 0x80:
                p += 3 * (1 << ((raw[pos + 9] & 7) + 1))
            p += 1  # LZW min code size
            while raw[p] != 0:
                p += 1 + raw[p]
            p += 1
            frames.append(bytes(pending_ext) + raw[pos:p])
            pending_ext.clear()
            pos = p
        else:
            break

    if len(frames) <= 32 and len(frames) > 2:
        pp = frames + frames[-2:0:-1]
        shift = phase_shift % len(pp)
        pp = pp[shift:] + pp[:shift]
        return b"".join(header_parts) + b"".join(pp) + b"\x3b"
    return raw


def main() -> None:
    svg_path = pathlib.Path("koi/aquarium.svg")
    svg = svg_path.read_text(encoding="utf-8")

    # 1. Scale fish up cleanly (idempotent if already scaled >= 1.0)
    def scale_repl(m: re.Match) -> str:
        val = float(m.group(1))
        if val < 1.0:
            val = min(1.8, val * 2.26)
        return f'<g transform="scale({val:.3f})">'

    svg = re.sub(r'<g transform="scale\(([0-9.]+)\)">', scale_repl, svg)

    # 2. Remove degenerate zero-length trailing Z on already-closed pathLife curves
    svg = re.sub(r'(<path id="pathLife\d+" d="[^"]*?) Z"', r'\1"', svg)

    # 3. Use constant arc-length speed (paced) instead of per-segment linear speed
    svg = svg.replace('calcMode="linear"', 'calcMode="paced"')

    # 4. Make each embedded koi GIF a seamless ping-pong loop (eliminates 2s teleport)
    idx = 0

    def gif_repl(m: re.Match) -> str:
        nonlocal idx
        raw = base64.b64decode(m.group(1))
        fixed = pingpong_gif(raw, idx * 5)
        idx += 1
        return "data:image/gif;base64," + base64.b64encode(fixed).decode("ascii")

    svg = re.sub(r"data:image/gif;base64,([A-Za-z0-9+/=]+)", gif_repl, svg)
    svg_path.write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
