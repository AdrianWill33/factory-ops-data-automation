CREATE TABLE dbo.production_orders (
    order_id VARCHAR(20) NOT NULL PRIMARY KEY,
    product_id VARCHAR(20) NOT NULL,
    planned_qty INT NOT NULL,
    actual_qty INT NOT NULL,
    planned_start_date DATE NOT NULL,
    planned_finish_date DATE NOT NULL,
    actual_finish_date DATE NOT NULL,
    production_line VARCHAR(50) NOT NULL,
    status VARCHAR(20) NOT NULL
);

CREATE TABLE dbo.inventory_records (
    material_id VARCHAR(20) NOT NULL,
    material_name NVARCHAR(100) NOT NULL,
    warehouse VARCHAR(50) NOT NULL,
    current_stock INT NOT NULL,
    safety_stock INT NOT NULL,
    updated_at DATETIME2 NOT NULL,
    CONSTRAINT pk_inventory_records PRIMARY KEY (material_id, warehouse)
);

CREATE TABLE dbo.material_consumption (
    order_id VARCHAR(20) NOT NULL,
    material_id VARCHAR(20) NOT NULL,
    planned_usage DECIMAL(18, 2) NOT NULL,
    actual_usage DECIMAL(18, 2) NOT NULL
);

CREATE TABLE dbo.shipment_orders (
    shipment_id VARCHAR(20) NOT NULL PRIMARY KEY,
    customer NVARCHAR(100) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    shipment_qty INT NOT NULL,
    planned_ship_date DATE NOT NULL,
    actual_ship_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL
);

CREATE TABLE dbo.quality_records (
    order_id VARCHAR(20) NOT NULL,
    product_id VARCHAR(20) NOT NULL,
    inspection_qty INT NOT NULL,
    defect_qty INT NOT NULL,
    defect_reason NVARCHAR(100) NOT NULL
);
