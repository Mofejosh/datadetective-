
# Import Flask to create the web application and render_template
# to load and display HTML pages.
from flask import Flask, render_template, request

# Import Python's built-in tools for reading CSV files.
import csv
import io
import base64
from datetime import datetime
from html import escape
import math
import statistics


# Import Matplotlib to create charts.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


# Import Flask tools for handling the web application.

# Create web application.
app = Flask(__name__)


# Read the uploaded CSV file and return its column names and records.
def read_csv_file(uploaded_file):

    # Convert the uploaded file into a text stream.
    text_file = io.TextIOWrapper(
        uploaded_file,
        encoding="utf-8-sig",
        newline=""
    )

    # Read the CSV file using Python's CSV reader.
    reader = csv.DictReader(text_file)

    # Extract the column names from the first row.
    column_names = reader.fieldnames

    # Convert the remaining rows into a list of dictionaries.
    records = list(reader)

    # Return the column names and records.
    return column_names, records


# Analyse missing values in each column.
def analyze_missing_values(column_names, records):

    missing_markers = {"", "null", "n/a", "na", "none", "nan"}

    missing_values = {}

    for column in column_names:

        missing_count = 0

        for record in records:

            value = record.get(column)

            if value is None or value.strip().lower() in missing_markers:
                missing_count += 1

        missing_values[column] = missing_count

    return missing_values


# Analyse duplicate records in the CSV file.
def analyze_duplicates(column_names, records):

    seen_records = set()
    duplicate_count = 0

    for record in records:

        record_values = tuple(
            record.get(column, "") for column in column_names
        )

        if record_values in seen_records:
            duplicate_count += 1
        else:
            seen_records.add(record_values)

    return duplicate_count


# Validate dates in a column named "date".
def analyze_dates(column_names, records):

    date_column = next(
        (
            column for column in column_names
            if column.strip().lower() == "date"
        ),
        None
    )

    if date_column is None:
        return {
            "column_found": False,
            "valid_count": 0,
            "missing_count": 0,
            "invalid_count": 0
        }

    date_formats = [
        "%m/%d/%Y",
        "%m/%d/%y",
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%m-%d-%Y",
        "%B %d, %Y",
        "%b %d, %Y",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S"
    ]

    missing_markers = {"", "null", "n/a", "na", "none", "nan"}

    valid_count = 0
    missing_count = 0
    invalid_count = 0

    for record in records:

        value = record.get(date_column)

        if value is None or value.strip().lower() in missing_markers:
            missing_count += 1
            continue

        clean_value = value.strip()
        valid_date = False

        for date_format in date_formats:

            try:
                datetime.strptime(clean_value, date_format)
                valid_date = True
                break

            except ValueError:
                pass

        if valid_date:
            valid_count += 1
        else:
            invalid_count += 1

    return {
        "column_found": True,
        "valid_count": valid_count,
        "missing_count": missing_count,
        "invalid_count": invalid_count
    }


# Analyse numeric values in columns that appear to contain numbers.
def analyze_numeric_values(column_names, records):

    missing_markers = {"", "null", "n/a", "na", "none", "nan"}

    numeric_results = {}

    for column in column_names:

        valid_count = 0
        invalid_count = 0
        negative_count = 0
        non_missing_count = 0

        for record in records:

            value = record.get(column)

            if value is None or value.strip().lower() in missing_markers:
                continue

            non_missing_count += 1

            try:
                number = float(value.strip())

                if not math.isfinite(number):
                    invalid_count += 1
                    continue

                valid_count += 1

                if number < 0:
                    negative_count += 1

            except ValueError:
                invalid_count += 1

        # Only report columns where at least half of the
        # non-missing values can be interpreted as numbers.
        if (
            non_missing_count > 0
            and valid_count / non_missing_count >= 0.5
        ):

            numeric_results[column] = {
                "valid_count": valid_count,
                "invalid_count": invalid_count,
                "negative_count": negative_count
            }

    return numeric_results


# Calculate statistical summaries for numeric columns.
def analyze_numeric_statistics(column_names, records):

    missing_markers = {"", "null", "n/a", "na", "none", "nan"}

    statistical_results = {}

    for column in column_names:

        numbers = []
        non_missing_count = 0

        for record in records:

            value = record.get(column)

            if value is None or value.strip().lower() in missing_markers:
                continue

            non_missing_count += 1

            try:
                number = float(value.strip())

                if math.isfinite(number):
                    numbers.append(number)

            except ValueError:
                continue

        # Only calculate statistics for columns where at least
        # half of the non-missing values are valid numbers.
        if (
            non_missing_count > 0
            and len(numbers) / non_missing_count >= 0.5
            and numbers
        ):

            statistical_results[column] = {
                "minimum": min(numbers),
                "maximum": max(numbers),
                "average": statistics.mean(numbers),
                "median": statistics.median(numbers),
                "total": sum(numbers)
            }

    return statistical_results


# Create automatic insights from the analysis results.
def analyze_data_insights(
    column_names,
    records,
    missing_values,
    duplicate_count,
    numeric_results,
    statistical_results
):

    insights = []
    warnings = []

    row_count = len(records)

    if row_count == 0:
        insights.append("The CSV file contains no data rows.")
        return insights, warnings

    # Find the column with the most missing values.
    most_missing_column = max(
        missing_values,
        key=missing_values.get
    )

    most_missing_count = missing_values[most_missing_column]

    if most_missing_count > 0:

        missing_percentage = (
            most_missing_count / row_count
        ) * 100

        insights.append(
            f"The column '{most_missing_column}' has the most missing "
            f"values: {most_missing_count} "
            f"({missing_percentage:.1f}% of its rows)."
        )

    else:

        insights.append("No missing values were found.")

    # Find the column with the most complete data.
    most_complete_column = min(
        missing_values,
        key=missing_values.get
    )

    most_complete_count = (
        row_count - missing_values[most_complete_column]
    )

    completeness_percentage = (
        most_complete_count / row_count
    ) * 100

    insights.append(
        f"The column '{most_complete_column}' has the most complete "
        f"data, with {completeness_percentage:.1f}% of its rows filled."
    )

    # Find the numeric column with the highest average.
    if statistical_results:

        highest_average_column = max(
            statistical_results,
            key=lambda column: statistical_results[column]["average"]
        )

        highest_average = statistical_results[
            highest_average_column
        ]["average"]

        insights.append(
            f"The numeric column '{highest_average_column}' "
            f"has the highest average: {highest_average:,.2f}."
        )

    else:

        insights.append(
            "No suitable numeric columns were found for comparison."
        )

    # Report duplicate records.
    if duplicate_count > 0:

        insights.append(
            f"The dataset contains {duplicate_count} duplicate "
            f"record occurrences."
        )

        warnings.append(
            f"{duplicate_count} duplicate record occurrences were detected."
        )

    else:

        insights.append("No duplicate records were found.")

    # Identify columns with missing values.
    for column, count in missing_values.items():

        if count > 0:

            warnings.append(
                f"The column '{column}' contains {count} missing values."
            )

    # Identify invalid and negative numeric values.
    for column, results in numeric_results.items():

        if results["invalid_count"] > 0:

            warnings.append(
                f"The column '{column}' contains "
                f"{results['invalid_count']} invalid numeric values."
            )

        if results["negative_count"] > 0:

            warnings.append(
                f"The column '{column}' contains "
                f"{results['negative_count']} negative values. "
                "Check whether these values are expected."
            )

    return insights, warnings


# Create a bar chart showing missing values in each column.
def create_missing_values_chart(column_names, missing_values):

    # Get the number of missing values for each column.
    missing_counts = [
        missing_values[column] for column in column_names
    ]

    # Create the chart.
    figure, axis = plt.subplots(figsize=(10, 6))

    axis.barh(column_names, missing_counts)

    axis.set_title("Missing Values by Column")
    axis.set_xlabel("Number of Missing Values")
    axis.set_ylabel("CSV Columns")

    # Display the largest bars at the top.
    axis.invert_yaxis()

    # Add space around the chart.
    figure.tight_layout()

    # Save the chart in memory instead of creating a file.
    image_buffer = io.BytesIO()

    figure.savefig(
        image_buffer,
        format="png",
        bbox_inches="tight"
    )

    plt.close(figure)

    # Convert the chart image into Base64 text.
    image_buffer.seek(0)

    chart_image = base64.b64encode(
        image_buffer.getvalue()
    ).decode("utf-8")

    return chart_image


# Create histograms showing the distribution of numeric values.
def create_numeric_distribution_charts(numeric_results, records):

    missing_markers = {"", "null", "n/a", "na", "none", "nan"}

    distribution_charts = {}

    # Create one histogram for each detected numeric column.
    for column in numeric_results:

        numbers = []

        # Collect valid numeric values from the column.
        for record in records:

            value = record.get(column)

            if value is None or value.strip().lower() in missing_markers:
                continue

            try:
                number = float(value.strip())

                if math.isfinite(number):
                    numbers.append(number)

            except ValueError:
                continue

        # Skip columns that do not contain valid numbers.
        if not numbers:
            continue

        # Choose a reasonable number of histogram bars.
        bin_count = min(
            20,
            max(5, int(math.sqrt(len(numbers))))
        )

        # Create a separate chart for this numeric column.
        figure, axis = plt.subplots(figsize=(9, 4.5))

        axis.hist(
            numbers,
            bins=bin_count,
            edgecolor="black"
        )

        axis.set_title(f"Distribution of {column}")
        axis.set_xlabel(column)
        axis.set_ylabel("Number of Records")

        # Add space around the chart.
        figure.tight_layout()

        # Save the chart in memory instead of creating a file.
        image_buffer = io.BytesIO()

        figure.savefig(
            image_buffer,
            format="png",
            bbox_inches="tight"
        )

        plt.close(figure)

        # Convert the chart image into Base64 text.
        image_buffer.seek(0)

        chart_image = base64.b64encode(
            image_buffer.getvalue()
        ).decode("utf-8")

        distribution_charts[column] = chart_image

    return distribution_charts


# Define the homepage route.
# A decorator that uses "/" to render and return
# the index.html template.
@app.route("/")
def home():

    return render_template("index.html")


# Define the route responsible for analysing uploaded CSV files.
# This route accepts POST requests submitted through the upload form.
@app.route("/analyze", methods=["POST"])
def analyze():

    # Retrieve the uploaded file from the submitted form.
    uploaded_file = request.files.get("csv_file")

    # Check whether the user selected a file.
    if not uploaded_file or uploaded_file.filename == "":
        return "Please select a CSV file."

    filename = escape(uploaded_file.filename)

    # Check whether the file has a CSV extension.
    if not uploaded_file.filename.lower().endswith(".csv"):
        return "Please upload a file with a .csv extension."

    try:

        # Read the uploaded CSV file.
        column_names, records = read_csv_file(uploaded_file)

    except (UnicodeDecodeError, csv.Error):
        return "The file could not be read. Please check your CSV file."

    # Check whether the CSV file contains column names.
    if not column_names:
        return "The CSV file is empty or does not contain column names."

    # Count the number of rows and columns.
    row_count = len(records)
    column_count = len(column_names)

    # Analyse missing values.
    missing_values = analyze_missing_values(
        column_names,
        records
    )

    # Analyse duplicate records.
    duplicate_count = analyze_duplicates(
        column_names,
        records
    )

    # Validate dates.
    date_results = analyze_dates(
        column_names,
        records
    )

    # Analyse numeric values.
    numeric_results = analyze_numeric_values(
        column_names,
        records
    )

    # Calculate statistical summaries.
    statistical_results = analyze_numeric_statistics(
        column_names,
        records
    )

    # Create automatic data insights.
    insights, warnings = analyze_data_insights(
        column_names,
        records,
        missing_values,
        duplicate_count,
        numeric_results,
        statistical_results
    )

    # Create the missing-values chart.
    chart_image = create_missing_values_chart(
        column_names,
        missing_values
    )

    # Create numeric distribution charts.
    distribution_charts = create_numeric_distribution_charts(
        numeric_results,
        records
    )

    # Build the missing-values report.
    missing_report = ""

    for column, count in missing_values.items():

        safe_column = escape(column)

        missing_report += f"""
        <p><strong>{safe_column}:</strong>
        {count} missing values</p>
        """

    # Build the numeric-validation report.
    numeric_report = ""

    if numeric_results:

        for column, results in numeric_results.items():

            safe_column = escape(column)

            numeric_report += f"""
            <h3>{safe_column}</h3>

            <p>Valid numbers: {results["valid_count"]}</p>

            <p>Invalid numbers: {results["invalid_count"]}</p>

            <p>Negative numbers: {results["negative_count"]}</p>
            """

    else:

        numeric_report = """
        <p>No columns containing numeric data were detected.</p>
        """

    # Build the statistical summary report.
    statistical_report = ""

    if statistical_results:

        for column, results in statistical_results.items():

            safe_column = escape(column)

            statistical_report += f"""
            <h3>{safe_column}</h3>

            <p>Minimum: {results["minimum"]:,.2f}</p>

            <p>Maximum: {results["maximum"]:,.2f}</p>

            <p>Average: {results["average"]:,.2f}</p>

            <p>Median: {results["median"]:,.2f}</p>

            <p>Total: {results["total"]:,.2f}</p>
            """

    else:

        statistical_report = """
        <p>No numeric columns were available for statistical analysis.</p>
        """

    # Build the numeric distribution chart report.
    distribution_report = ""

    if distribution_charts:

        for column, distribution_image in distribution_charts.items():

            safe_column = escape(column)

            distribution_report += f"""
            <h3>{safe_column}</h3>

            <img
                class="chart"
                src="data:image/png;base64,{distribution_image}"
                alt="Histogram showing the distribution of {safe_column}"
            >
            """

    else:

        distribution_report = """
        <p>No numeric data was available to create distribution charts.</p>
        """

    # Build the automatic insights report.
    insights_report = ""

    for insight in insights:

        insights_report += f"""
        <li>{escape(insight)}</li>
        """

    # Build the data-quality warnings report.
    warnings_report = ""

    if warnings:

        for warning in warnings:

            warnings_report += f"""
            <li>{escape(warning)}</li>
            """

    else:

        warnings_report = """
        <li>No data-quality warnings were detected.</li>
        """

    # Build the date-validation report.
    if date_results["column_found"]:

        date_report = f"""
        <h2>Date Validation Report</h2>

        <p>Valid dates: {date_results["valid_count"]}</p>

        <p>Missing dates: {date_results["missing_count"]}</p>

        <p>Invalid dates: {date_results["invalid_count"]}</p>
        """

    else:

        date_report = """
        <h2>Date Validation Report</h2>
        <p>No column named "date" was found in this CSV file.</p>
        """

    # Display the results of reading the CSV file.
    return f"""
    <!DOCTYPE html>
    <html lang="en">

    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">

        <title>Data Detective - Analysis Results</title>

        <style>

            body {{
                font-family: Arial, sans-serif;
                background-color: #f4f6f9;
                color: #263445;
                margin: 0;
                padding: 30px;
            }}

            .container {{
                max-width: 900px;
                margin: auto;
                background-color: white;
                padding: 35px;
                border-radius: 12px;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
            }}

            h1 {{
                color: #245b83;
                text-align: center;
            }}

            h2 {{
                color: #245b83;
                margin-top: 35px;
                border-bottom: 1px solid #dce3ea;
                padding-bottom: 10px;
            }}

            h3 {{
                color: #426b89;
                margin-top: 22px;
            }}

            p, li {{
                line-height: 1.6;
            }}

            li {{
                margin-bottom: 12px;
            }}

            .chart {{
                width: 100%;
                height: auto;
                margin-top: 15px;
                border-radius: 8px;
            }}

            .insights {{
                background-color: #f0f6fb;
                padding: 20px 35px;
                border-radius: 8px;
            }}

            .warnings {{
                background-color: #fff7e8;
                padding: 20px 35px;
                border-radius: 8px;
            }}

            .back-button {{
                display: inline-block;
                margin-top: 30px;
                padding: 12px 22px;
                background-color: #245b83;
                color: white;
                text-decoration: none;
                border-radius: 6px;
            }}

            .back-button:hover {{
                background-color: #174365;
            }}

        </style>
    </head>

    <body>

        <div class="container">

            <h1>Data Detective</h1>

            <h2>CSV Analysis Results</h2>

            <p><strong>CSV file successfully read!</strong></p>

            <p>Filename: {filename}</p>

            <p>Number of rows: {row_count}</p>

            <p>Number of columns: {column_count}</p>

            <p>
                Column names:
                {", ".join(escape(column) for column in column_names)}
            </p>

            <h2>Automatic Data Insights</h2>

            <p>
                Here are some important findings from your dataset.
            </p>

            <ul class="insights">
                {insights_report}
            </ul>

            <h2>Data Quality Warnings</h2>

            <p>
                These findings may need further investigation.
            </p>

            <ul class="warnings">
                {warnings_report}
            </ul>

            <h2>Missing Values Report</h2>

            {missing_report}

            <h2>Missing Values Chart</h2>

            <p>
                This chart shows the number of missing values
                in each column of your CSV file.
            </p>

            <img
                class="chart"
                src="data:image/png;base64,{chart_image}"
                alt="Bar chart showing missing values in each CSV column"
            >

            <h2>Duplicate Records Report</h2>

            <p>{duplicate_count} duplicate records found.</p>

            <h2>Numeric Data Validation Report</h2>

            <p>
                This report checks columns that appear to contain
                numeric values.
            </p>

            {numeric_report}

            <h2>Statistical Summary Report</h2>

            <p>
                This report provides statistical information
                about the detected numeric columns.
            </p>

            {statistical_report}

            <h2>Numeric Data Distribution</h2>

            <p>
                These histograms show how numeric values are
                distributed across the detected numeric columns.
                Taller bars represent value ranges that occur more often.
            </p>

            {distribution_report}

            {date_report}

            <a class="back-button" href="/">
                Investigate Another File
            </a>

        </div>

    </body>
    </html>
    """


# Start the Flask development server
# if condition is True
def main():

    app.run(debug=True)


if __name__ == "__main__":
    main()
