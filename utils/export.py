
import pandas as pd
from io import BytesIO


def export_to_csv(data):
    df = pd.DataFrame(data)
    return df.to_csv(index=False).encode("utf-8")


def export_to_excel(data, sheet_name="Report"):
    output = BytesIO()

    df = pd.DataFrame(data)

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(
            writer,
            index=False,
            sheet_name=sheet_name
        )

    return output.getvalue()
