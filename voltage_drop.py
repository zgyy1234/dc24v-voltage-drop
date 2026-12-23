#!/usr/bin/env python3
"""DC24V 电缆压降计算器（零依赖）。

按铜导体电阻率估算直流回路（去线 + 回线）的电压降，
判断末端电压是否还在可接受范围内。
"""

import argparse
import sys

# 铜电阻率，单位 Ω·mm²/m（约 20°C）
COPPER_RESISTIVITY = 0.0175


def calc(length, area, current, voltage=24.0, limit=5.0):
    """计算电缆压降。

    参数：
        length: 单程长度，单位 m
        area: 导体截面积，单位 mm²
        current: 负载电流，单位 A
        voltage: 电源电压，单位 V（默认 24）
        limit: 允许压降百分比阈值（默认 5）

    返回 dict：回路电阻 resistance(Ω)、压降 drop_v(V)、
    压降百分比 drop_pct(%)、末端电压 end_v(V)、是否合格 ok(bool)。
    任一参数 ≤ 0 时抛出 ValueError。
    """
    for name, value in (
        ("length（单程长度）", length),
        ("area（截面积）", area),
        ("current（电流）", current),
        ("voltage（电源电压）", voltage),
        ("limit（压降阈值）", limit),
    ):
        if value <= 0:
            raise ValueError(f"{name} 必须大于 0，收到 {value}")

    resistance = 2 * COPPER_RESISTIVITY * length / area
    drop_v = current * resistance
    drop_pct = drop_v / voltage * 100
    end_v = voltage - drop_v
    return {
        "resistance": resistance,
        "drop_v": drop_v,
        "drop_pct": drop_pct,
        "end_v": end_v,
        "ok": drop_pct <= limit,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="DC24V 电缆压降计算器：按单程长度、截面积和电流估算回路压降。"
    )
    parser.add_argument("--length", type=float, required=True,
                        help="单程长度，单位 m")
    parser.add_argument("--area", type=float, required=True,
                        help="导体截面积，单位 mm²")
    parser.add_argument("--current", type=float, required=True,
                        help="负载电流，单位 A")
    parser.add_argument("--voltage", type=float, default=24.0,
                        help="电源电压，单位 V（默认 24）")
    parser.add_argument("--limit", type=float, default=5.0,
                        help="允许压降百分比阈值（默认 5）")
    args = parser.parse_args(argv)

    try:
        result = calc(args.length, args.area, args.current,
                      voltage=args.voltage, limit=args.limit)
    except ValueError as exc:
        print(f"参数错误：{exc}", file=sys.stderr)
        return 2

    print(f"电源电压：{args.voltage:g} V")
    print(f"单程长度：{args.length:g} m，截面积：{args.area:g} mm²，"
          f"电流：{args.current:g} A")
    print(f"回路电阻：{result['resistance']:.4f} Ω")
    print(f"压降：{result['drop_v']:.3f} V（{result['drop_pct']:.2f}%）")
    print(f"末端电压：{result['end_v']:.3f} V")
    if result["ok"]:
        print(f"结论：OK，压降在 {args.limit:g}% 以内。")
    else:
        print(f"结论：警告，压降超过 {args.limit:g}%，"
              "建议加大截面积、缩短走线或降低负载电流。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
