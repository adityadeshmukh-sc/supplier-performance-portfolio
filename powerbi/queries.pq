// Create a TEXT parameter named ProjectRoot containing your extracted folder path.
// Create EACH query below separately; do not paste this entire file as one query.
// Query name: Lines
let
    Source = Csv.Document(File.Contents(ProjectRoot & "/outputs/line_metrics.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {
        {"line_id", type text}, {"po_id", type text}, {"supplier_id", type text}, {"supplier_name", type text},
        {"product_id", type text}, {"product_name", type text}, {"category", type text}, {"criticality", type text},
        {"order_date", type date}, {"promised_date", type date}, {"month", type text},
        {"ordered_qty", Int64.Type}, {"received_qty", Int64.Type}, {"accepted_qty", Int64.Type}, {"rejected_qty", Int64.Type},
        {"received_by_due", Int64.Type}, {"accepted_by_due", Int64.Type}, {"on_time", Int64.Type}, {"in_full", Int64.Type},
        {"otif", Int64.Type}, {"quality_otif", Int64.Type}, {"lead_time_days", type number},
        {"purchase_cost", type number}, {"freight_cost", type number}, {"inspection_cost", type number},
        {"landed_cost", type number}, {"defect_handling_cost", type number}, {"total_cost", type number}, {"open_qty", Int64.Type}
    }, "en-GB")
in Types

// Query name: Suppliers
let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/suppliers.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"supplier_id", type text}, {"supplier_name", type text}, {"country", type text}})
in Types

// Query name: Products
let
    Source = Csv.Document(File.Contents(ProjectRoot & "/data/products.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Types = Table.TransformColumnTypes(Headers, {{"product_id", type text}, {"product_name", type text}, {"category", type text}, {"criticality", type text}, {"base_price", type number}}, "en-GB")
in Types
