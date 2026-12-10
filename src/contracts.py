import pandera as pa
from pandera import Column, Check, DataFrameSchema

RawEcommerceSchema = DataFrameSchema({
    "user_id": Column(str, Check.str_matches(r"^USR_\d{4}$"), nullable=False),
    "item_id": Column(str, Check.str_matches(r"^PROD_\d{3}_[A-Z]+$"), nullable=False),
    "timestamp": Column(pa.DateTime, nullable=False),
    "price": Column(float, Check.greater_than(0.0), nullable=False),
    "user_age": Column(float, Check.in_range(14.0, 100.0), nullable=True),
    "category": Column(str, Check.isin(["electronics", "accessory", "gaming", "audio"]), nullable=False),
    "is_purchased": Column(int, Check.isin([0, 1]), nullable=False),
}, strict=True, coerce=True)