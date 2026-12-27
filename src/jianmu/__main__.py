"""Command-line interface for jianmu."""
import argparse
import json
import sys

from jianmu import core


def main(argv=None):
    parser = argparse.ArgumentParser(prog="jianmu", description="建木: 共治标准树：成员注册、提案权限校验、枝条由可复算的确定性检查裁决，支持整树序列化。")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("demo", help="run a registration/proposal/validation demo")
    p.set_defaults(func=cmd_jianmu_demo)
    args = parser.parse_args(argv)
    try:
        return args.func(args) or 0
    except Exception as exc:  # noqa: BLE001
        print("error: %s" % exc, file=sys.stderr)
        return 1


def cmd_jianmu_demo(args):
    tree = core.GovernanceTree()
    tree.register("a1", "Alice")
    tree.register("a2", "Bob")
    b1 = tree.propose_branch("a1", "root", "提案一", "内容一")
    b2 = tree.propose_branch("a2", "root", "提案一", "内容二")  # 同名兄弟枝
    print("b1 problems:", tree.validate(b1.branch_id))
    print("b2 problems:", tree.validate(b2.branch_id))
    tree.decide(b1.branch_id, True)
    print("b1 merged:", b1.status)


if __name__ == "__main__":
    sys.exit(main())
