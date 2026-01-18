# 测试用例规范

## 一、TypeScript Interface（推荐直接给生成器用）

```typescript
export type Priority = "P1" | "P2" | "P3" | "P4" | "P5";
export type YesNo = "是" | "否";

export type TestType =
  | "功能"
  | "兼容性"
  | "易用性"
  | "性能"
  | "稳定性"
  | "安全性"
  | "可靠性"
  | "效果（AI类、资源类）"
  | "效果（硬件器件类）"
  | "可维护性"
  | "可移植性"
  | "埋点";

export interface ImportRow {
  // 必填（保证能导入）
  优先级: Priority;
  用例标题: string;     // 非空
  操作步骤: string;     // 非空，建议: "1. ...\n2. ..."
  预期结果: string;     // 非空，建议: "1. ...\n2. ..."
  测试类型: TestType;   // 严格命中枚举

  // 可选（模型可不输出）
  一级分组?: string;
  二级分组?: string;
  三级分组?: string;
  四级分组?: string;
  五级分组?: string;

  编号?: string;        // 建议空，让平台生成
  测试项?: string;
  需求ID?: string;      // 多值逗号拼接
  前置条件?: string;
  是否反向用例?: YesNo; // 可选，但建议填
  标签?: string;        // 多值逗号拼接
}
```

## 二、极简 JSON Schema（用于最后一道校验闸门）

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ImportRowMinimal",
  "type": "object",
  "additionalProperties": false,
  "required": ["优先级", "用例标题", "操作步骤", "预期结果", "测试类型"],
  "properties": {
    "优先级": { "type": "string", "enum": ["P1", "P2", "P3", "P4", "P5"] },
    "用例标题": { "type": "string", "minLength": 1 },
    "操作步骤": { "type": "string", "minLength": 1 },
    "预期结果": { "type": "string", "minLength": 1 },
    "测试类型": {
      "type": "string",
      "enum": [
        "功能",
        "兼容性",
        "易用性",
        "性能",
        "稳定性",
        "安全性",
        "可靠性",
        "效果（AI类、资源类）",
        "效果（硬件器件类）",
        "可维护性",
        "可移植性",
        "埋点"
      ]
    },
    "一级分组": { "type": "string" },
    "二级分组": { "type": "string" },
    "三级分组": { "type": "string" },
    "四级分组": { "type": "string" },
    "五级分组": { "type": "string" },
    "编号": { "type": "string" },
    "测试项": { "type": "string" },
    "需求ID": { "type": "string" },
    "前置条件": { "type": "string" },
    "是否反向用例": { "type": "string", "enum": ["是", "否"] },
    "标签": { "type": "string" }
  }
}
```

## 三、生成侧的"硬要求"（足够导入且不复杂）

### 1. 测试类型枚举
- **测试类型**必须从上面枚举里选一个
- 别输出"功能测试"，要输出"功能"

### 2. 操作步骤/预期结果格式
不必强制换行。平台那两个字段本质就是"一个 string"，能导入就行。

**三种都合法、实现成本从低到高：**

#### 方式 1：最省事 - 一行字符串
- **操作步骤**：打开登录页，输入用户名密码，点击登录，检查跳转成功
- **预期结果**：登录成功并进入首页，展示当前用户信息

#### 方式 2：轻量但可读 - 用分号/顿号分隔
- **操作步骤**：1.打开登录页；2.输入用户名密码；3.点击登录；4.检查跳转
- **预期结果**：1.登录成功；2.进入首页；3.用户信息展示正确

#### 方式 3：标准化（可选）- `\n` 多行编号
等要做批量审阅/自动化对齐时再启用也不迟。

**结论**：不需要换行。只要保证操作步骤、预期结果为非空字符串即可。可以在 schema 里保持 `string(minLength=1)`，完全不约束换行格式。