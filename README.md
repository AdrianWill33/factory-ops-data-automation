# Factory Ops Data Automation

一个面向工厂数字化实习岗位的入门级数据项目，模拟 ERP/MES 场景下的生产、库存、物料消耗、质检和发货数据，并用 Python、SQL Server 脚本、dbt 模型和 Excel 报表完成基础分析。

## 项目目标

业务人员每天需要从多个 Excel 表中手工整理生产异常、库存预警、物料超耗和发货延期信息。这个项目模拟将这些数据统一清洗、建模和输出报表，减少人工整理工作。

## 技术栈

- Python: 数据生成、数据校验、自动化 Excel 报表
- Pandas: 数据清洗、指标计算与报表数据整理
- SQL Server: 表结构设计与业务查询
- dbt: staging、intermediate、marts 三层数据模型

## 目录结构

```text
data/
  raw/                 # 模拟原始 CSV 数据
  output/              # 自动生成的 Excel 报表
dbt_factory_ops/
  models/              # dbt 分层模型
docs/
  business_process.md  # 业务流程图和需求说明
scripts/
  generate_sample_data.py
  generate_excel_report.py
sql/
  01_schema.sql
  02_core_queries.sql
knowledge/
  factory_kpi_knowledge.csv
```

## 快速运行

安装依赖：

```bash
pip install -r requirements.txt
```

生成模拟数据：

```bash
python scripts/generate_sample_data.py
```

生成 Excel 报表：

```bash
python scripts/generate_excel_report.py
```

报表会输出到：

```text
data/output/factory_ops_report.xlsx
```

## 报表内容

Excel 报表包含：

- `dashboard`: 核心指标汇总
- `inventory_warning`: 库存低于安全库存的物料
- `production_exceptions`: 延期、低达成率或低良品率工单
- `material_overuse`: 实际用料超过计划用料的记录
- `shipment_delay`: 发货延期订单
- `daily_summary`: 每日生产汇总
- `kpi_knowledge`: 指标说明知识库

## SQL Server 部分

`sql/01_schema.sql` 提供建表语句，`sql/02_core_queries.sql` 提供常用业务查询，包括：

- 库存预警查询
- 生产延期查询
- 生产达成率低于 95% 查询
- 物料超耗查询
- 发货延期查询
- 每日产量汇总

## dbt 分层设计

dbt 模型放在 `dbt_factory_ops/models`：

- `staging`: 统一字段命名和类型转换
- `intermediate`: 计算生产效率、库存风险、发货延期等业务中间表
- `marts`: 输出最终报表层数据

## 简历描述参考

基于 SQL Server、dbt 和 Python 搭建工厂生产库存数据分析项目，模拟 ERP/MES 场景下的生产工单、库存、物料消耗、质检和物流发货数据。使用 dbt 构建 staging、intermediate、marts 三层数据模型，沉淀生产达成率、库存预警、物料超耗、发货延期等核心指标；使用 Python + Pandas 完成数据清洗、异常识别和 Excel 报表自动生成，并输出业务流程图和指标说明文档，用于模拟数字化系统测试和业务培训场景。
