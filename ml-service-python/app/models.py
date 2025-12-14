from pydantic import BaseModel, Field
from typing import List, Optional, Any

class InvoiceLineItem(BaseModel):
    """Defines a single line item from an invoice."""
    item_description: Optional[str] = Field(None, alias="item_desc")
    item_quantity: Optional[str] = Field(None, alias="item_qty")
    item_unit_price: Optional[str] = Field(None, alias="item_unit_price")
    item_total: Optional[str] = Field(None, alias="item_total")

class PredictionResponse(BaseModel):
    """The structured JSON response for a processed invoice."""
    invoice_number: Optional[str] = Field(None, alias="invoice_id")
    vendor: Optional[str] = Field(None, alias="vendor_name")
    date: Optional[str] = Field(None, alias="date")
    total: Optional[str] = Field(None, alias="total")
    items: List[InvoiceLineItem] = []

    class Config:
        allow_population_by_field_name = True
