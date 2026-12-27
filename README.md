# jianmu
Reserved name placeholder

---

## 建木（jianmu）

> 众木成树，枝枝可溯

共治标准树：成员注册、提案权限校验、枝条由可复算的确定性检查裁决，支持整树序列化。

零第三方依赖，纯 Python 标准库实现。

## 安装

```bash
pip install -e .
```

## 命令行

```bash
python -m jianmu demo   # 演示：注册成员、提案、校验、合并
```

## 库用法

```python
from jianmu.core import GovernanceTree

tree = GovernanceTree()
tree.register("a1", "Alice")
b = tree.propose_branch("a1", "root", "标题", "内容")
print(tree.validate(b.branch_id))   # [] 表示可合并
```

## 测试

```bash
python -m pytest tests/ -q
# 或
python -m unittest discover -s tests -v
```
