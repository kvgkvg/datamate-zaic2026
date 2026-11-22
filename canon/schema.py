"""Canonical vocabulary / Từ vựng chuẩn, independent of any shop's headers.

Unknown optional tables stay absent / Bảng tùy chọn chưa biết không được tạo.
Unmapped cells survive as x_* columns / Giữ cột nguồn chưa ánh xạ.
"""
from __future__ import annotations

from datetime import date as Date, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Status = Literal['completed', 'cancelled', 'returned', 'delivering']
PaymentMethod = Literal['cash', 'transfer', 'ewallet', 'cod', 'debt', 'card', 'other']


class Row(BaseModel):
    """Nullable canonical row; preserve extensions / Dòng chuẩn, giữ phần mở rộng."""
    model_config = ConfigDict(extra='allow')


class Order(Row):
    """Đơn bán / Sales order; monetary amounts are dong."""
    order_id: str
    order_date: Date | None = None
    order_ts: datetime | None = None
    status: Status | None = None
    customer_id: str | None = None
    customer_name: str | None = None
    customer_phone: str | None = None
    customer_group: str | None = None
    is_walkin: bool | None = None
    payment_method: PaymentMethod | None = None
    channel: str | None = None
    is_marketplace: bool | None = None
    staff_id: str | None = None
    staff_name: str | None = None
    shift: str | None = None
    table: str | None = None
    area: str | None = None
    goods_total: float | None = None
    order_discount: float | None = None
    shipping_fee: float | None = None
    payable_total: float | None = None
    paid_at_order: float | None = None
    debt_remaining_at_end: float | None = None
    due_date: Date | None = None
    note: str | None = None
    source: str | None = None


class Line(Row):
    """Dòng hàng / Sale line; cost_per_unit is per sold unit, not base unit."""
    order_id: str
    line_no: int | None = None
    product_id: str | None = None
    product_name: str | None = None
    unit: str | None = None
    qty: float | None = None
    qty_base: float | None = None
    unit_price: float | None = None
    line_discount: float | None = None
    line_amount: float | None = None
    cost_per_unit: float | None = None
    returned_qty: float | None = None
    is_non_goods: bool | None = None
    imei: str | None = None
    extra: dict[str, Any] = Field(default_factory=dict)


class Sales(Order, Line):
    """Mỗi dòng một mặt hàng của đơn, thông tin đơn lặp lại trên các dòng."""


class Product(Row):
    """Danh mục hàng / Product master, base-unit costs."""
    product_id: str | None = None
    name: str | None = None
    aliases: list[str] = Field(default_factory=list)
    category: str | None = None
    base_unit: str | None = None
    cost_base: float | None = None
    price: float | None = None
    is_rx: bool | None = None
    active_ingredient: str | None = None
    brand: str | None = None
    size: str | None = None
    is_made_to_order: bool | None = None
    active: bool | None = None


class UnitConversion(Row):
    """Quy đổi đơn vị / Product key, unit and multiplier to base."""
    product: str | None = None
    unit: str | None = None
    factor_to_base: float | None = None
    parent_unit: str | None = None


class Customer(Row):
    """Khách hàng / Customer master."""
    customer_id: str | None = None
    name: str | None = None
    phone: str | None = None
    group: str | None = None
    address: str | None = None
    gender: str | None = None
    birthday: Date | None = None
    registered_date: Date | None = None


class Payment(Row):
    """Thanh toán / Receipt against an order."""
    order_id: str | None = None
    pay_date: Date | None = None
    amount: float | None = None
    method: PaymentMethod | None = None


class Purchase(Row):
    """Nhập hàng / Flattened purchase header and line."""
    receipt_id: str | None = None
    date: Date | None = None
    supplier: str | None = None
    status: str | None = None
    product: str | None = None
    qty: float | None = None
    unit: str | None = None
    unit_price: float | None = None
    line_amount: float | None = None
    receipt_total: float | None = None
    note: str | None = None


class Stock(Row):
    """Tồn chụp / Stock snapshot at as_of."""
    product: str | None = None
    qty_base: float | None = None
    as_of: Date | None = None


class StockLedger(Row):
    """Sổ kho / Stock changes and running balance."""
    product: str | None = None
    ts: datetime | None = None
    delta: float | None = None
    balance: float | None = None


class Lot(Row):
    """Lô hàng / Lot with expiry and acquisition cost."""
    lot_id: str | None = None
    product: str | None = None
    expiry: Date | None = None
    qty_in: float | None = None
    unit_cost: float | None = None
    received_date: Date | None = None


class LineLot(Row):
    """Lô theo dòng bán / Sale-to-lot allocation."""
    order_id: str | None = None
    product: str | None = None
    lot_id: str | None = None
    qty: float | None = None


class PriceHistory(Row):
    """Lịch sử giá / Effective product prices."""
    product: str | None = None
    effective_date: Date | None = None
    new_price: float | None = None
    old_price: float | None = None


class Expense(Row):
    """Chi phí / Dated or monthly expense."""
    date: Date | None = None
    month: str | None = None
    category: str | None = None
    amount: float | None = None


class Delivery(Row):
    """Giao hàng / Delivery batch."""
    order_id: str | None = None
    batch_no: str | None = None
    delivery_date: Date | None = None
    driver: str | None = None
    product_id: str | None = None
    product_name: str | None = None
    qty: float | None = None
    unit: str | None = None
    vehicle_plate: str | None = None


TABLES = dict(orders=Order, lines=Line, sales=Sales, products=Product, unit_conversions=UnitConversion,
              customers=Customer, payments=Payment, purchases=Purchase, stock=Stock,
              stock_ledger=StockLedger, lots=Lot, line_lots=LineLot,
              price_history=PriceHistory, expenses=Expense, deliveries=Delivery)

# Parsing types belong to the canonical vocabulary, never to source column names.
NUMBERS = {'line_no', 'goods_total', 'order_discount', 'shipping_fee', 'payable_total',
           'paid_at_order', 'debt_remaining_at_end', 'qty', 'qty_base', 'unit_price',
           'line_discount', 'line_amount', 'cost_per_unit', 'returned_qty', 'cost_base',
           'price', 'factor_to_base', 'amount', 'receipt_total', 'delta', 'balance',
           'qty_in', 'unit_cost', 'new_price', 'old_price'}
DATES = {'order_date', 'order_ts', 'due_date', 'birthday', 'registered_date', 'pay_date',
         'date', 'as_of', 'ts', 'expiry', 'received_date', 'effective_date', 'delivery_date'}
BOOLEANS = {'is_walkin', 'is_marketplace', 'is_non_goods', 'is_rx', 'is_made_to_order', 'active'}


def fields_for(role):
    """Line exports may also carry repeated order headers."""
    if role.startswith('other:'):
        # Domain-specific tables may reuse concepts from any canonical model.
        return {field: info for model in TABLES.values() for field, info in model.model_fields.items()}
    return Sales.model_fields if role in ("sales", "lines") else TABLES[role].model_fields


def mapping_fields_for(role):
    """Allowed mapping targets, including preservation as an extra column."""
    return set(fields_for(role)) | {'extra'}

# Monetary fields only: quantities and conversion factors never inherit money units.
MONEY = {'goods_total', 'order_discount', 'shipping_fee', 'payable_total',
         'paid_at_order', 'debt_remaining_at_end', 'unit_price', 'line_discount',
         'line_amount', 'cost_per_unit', 'cost_base', 'price', 'amount',
         'receipt_total', 'unit_cost', 'new_price', 'old_price'}
