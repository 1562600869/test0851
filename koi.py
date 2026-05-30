#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import datetime

DATA_FILE = os.path.expanduser("~/.koi.json")

ACTIVITY_CHOICES = ["活跃", "正常", "迟钝"]
APPETITE_CHOICES = ["旺盛", "正常", "不食"]
ABNORMAL_CHOICES = ["无", "鳍烂", "白点", "体表溃疡"]


def validate_positive_int(value, field_name):
    if not isinstance(value, int) or value <= 0:
        print(f"❌ {field_name}必须是正整数")
        sys.exit(1)


def validate_activity(value):
    if value not in ACTIVITY_CHOICES:
        print(f"❌ activity必须是以下值之一：{', '.join(ACTIVITY_CHOICES)}")
        sys.exit(1)


def validate_appetite(value):
    if value not in APPETITE_CHOICES:
        print(f"❌ appetite必须是以下值之一：{', '.join(APPETITE_CHOICES)}")
        sys.exit(1)


def validate_abnormal(value):
    if value not in ABNORMAL_CHOICES:
        print(f"❌ abnormal必须是以下值之一：{', '.join(ABNORMAL_CHOICES)}")
        sys.exit(1)


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"kois": [], "next_id": 1}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def find_koi(data, koi_id):
    for koi in data["kois"]:
        if koi["id"] == koi_id:
            return koi
    return None


def cmd_add(args):
    validate_positive_int(args.length, "长度")
    validate_positive_int(args.weight, "重量")

    data = load_data()
    koi_id = data["next_id"]
    data["next_id"] += 1

    today = datetime.now().strftime("%Y-%m-%d")
    koi = {
        "id": koi_id,
        "name": args.name,
        "variety": args.variety,
        "origin": args.origin,
        "created_at": today,
        "measurements": [{
            "date": today,
            "length": args.length,
            "weight": args.weight
        }],
        "observations": []
    }
    data["kois"].append(koi)
    save_data(data)
    print(f"✅ 锦鲤已入档：ID={koi_id}，名称={koi['name']}")


def cmd_observe(args):
    validate_activity(args.activity)
    validate_appetite(args.appetite)
    validate_abnormal(args.abnormal)

    data = load_data()
    koi = find_koi(data, args.id)
    if not koi:
        print(f"❌ 未找到 ID={args.id} 的锦鲤")
        sys.exit(1)

    date_str = args.date or datetime.now().strftime("%Y-%m-%d")
    observation = {
        "date": date_str,
        "activity": args.activity,
        "appetite": args.appetite,
        "abnormal": args.abnormal
    }
    koi["observations"].append(observation)
    save_data(data)
    print(f"✅ 已记录 ID={args.id}（{koi['name']}）的观察数据")


def cmd_growth(args):
    data = load_data()
    koi = find_koi(data, args.id)
    if not koi:
        print(f"❌ 未找到 ID={args.id} 的锦鲤")
        sys.exit(1)

    print(f"\n📊 {koi['name']}（ID={koi['id']}）成长历史")
    print("-" * 40)
    print(f"{'日期':<12} {'长度(cm)':<10} {'重量(g)':<10}")
    print("-" * 40)
    for m in sorted(koi["measurements"], key=lambda x: x["date"], reverse=False):
        print(f"{m['date']:<12} {m['length']:<10} {m['weight']:<10}")
    print()


def cmd_alert(args):
    data = load_data()
    alert_list = []

    for koi in data["kois"]:
        if not koi["observations"]:
            continue
        latest = max(koi["observations"], key=lambda x: x["date"])
        if latest["activity"] == "迟钝" or latest["abnormal"] != "无":
            alert_list.append((koi, latest))

    if not alert_list:
        print("✅ 所有锦鲤状态正常")
        return

    print(f"\n⚠️  发现 {len(alert_list)} 条需要关注的锦鲤：")
    print("-" * 60)
    for koi, obs in alert_list:
        issues = []
        if obs["activity"] == "迟钝":
            issues.append(f"活力={obs['activity']}")
        if obs["abnormal"] != "无":
            issues.append(f"异常={obs['abnormal']}")
        print(f"ID={koi['id']}  {koi['name']:<10} 日期={obs['date']}  {', '.join(issues)}")
    print()


def cmd_measure(args):
    validate_positive_int(args.length, "长度")
    validate_positive_int(args.weight, "重量")

    data = load_data()
    koi = find_koi(data, args.id)
    if not koi:
        print(f"❌ 未找到 ID={args.id} 的锦鲤")
        sys.exit(1)

    date_str = args.date or datetime.now().strftime("%Y-%m-%d")
    measurement = {
        "date": date_str,
        "length": args.length,
        "weight": args.weight
    }
    koi["measurements"].append(measurement)
    save_data(data)
    print(f"✅ 已更新 ID={args.id}（{koi['name']}）的测量数据：{args.length}cm，{args.weight}g")


def cmd_list(args):
    data = load_data()
    if not data["kois"]:
        print("暂无锦鲤档案")
        return

    print(f"\n🐟 共 {len(data['kois'])} 条锦鲤档案")
    print("-" * 60)
    print(f"{'ID':<4} {'名称':<12} {'品种':<10} {'产地':<8} {'入档日期':<12}")
    print("-" * 60)
    for koi in sorted(data["kois"], key=lambda x: x["id"]):
        print(f"{koi['id']:<4} {koi['name']:<12} {koi['variety']:<10} {koi['origin']:<8} {koi['created_at']:<12}")
    print()


def main():
    parser = argparse.ArgumentParser(description="锦鲤档案管理工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_add = subparsers.add_parser("add", help="添加锦鲤档案")
    p_add.add_argument("name", help="锦鲤名称")
    p_add.add_argument("--variety", required=True, help="品种，如：昭和三色")
    p_add.add_argument("--length", type=int, required=True, help="长度（cm）")
    p_add.add_argument("--weight", type=int, required=True, help="重量（g）")
    p_add.add_argument("--origin", required=True, help="产地")

    p_observe = subparsers.add_parser("observe", help="记录日常观察")
    p_observe.add_argument("id", type=int, help="锦鲤ID")
    p_observe.add_argument("--date", help="观察日期（默认今天）")
    p_observe.add_argument("--activity", required=True, choices=ACTIVITY_CHOICES, help="活跃度")
    p_observe.add_argument("--appetite", required=True, choices=APPETITE_CHOICES, help="食欲")
    p_observe.add_argument("--abnormal", required=True, choices=ABNORMAL_CHOICES, help="异常情况")

    p_growth = subparsers.add_parser("growth", help="查看成长历史")
    p_growth.add_argument("id", type=int, help="锦鲤ID")

    subparsers.add_parser("alert", help="显示需要关注的锦鲤")

    p_measure = subparsers.add_parser("measure", help="更新测量数据")
    p_measure.add_argument("id", type=int, help="锦鲤ID")
    p_measure.add_argument("--date", help="测量日期（默认今天）")
    p_measure.add_argument("--length", type=int, required=True, help="长度（cm）")
    p_measure.add_argument("--weight", type=int, required=True, help="重量（g）")

    subparsers.add_parser("list", help="列出所有锦鲤")

    args = parser.parse_args()

    if args.command == "add":
        cmd_add(args)
    elif args.command == "observe":
        cmd_observe(args)
    elif args.command == "growth":
        cmd_growth(args)
    elif args.command == "alert":
        cmd_alert(args)
    elif args.command == "measure":
        cmd_measure(args)
    elif args.command == "list":
        cmd_list(args)


if __name__ == "__main__":
    main()
