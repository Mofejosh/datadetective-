# Imports that allow us create a file-like object
# To test on and also access to functions in project.py

import io
import project

# Test to read csv file created
def test_read_csv_file():
    uploaded_file = io.BytesIO(
        b"company,industry\nGoogle,Technology\nAmazon,Retail\n"
    )
    # Check column names that are correct
    column_names, records = project.read_csv_file(uploaded_file)

    # Check the 2 records and their data
    assert column_names == ["company", "industry"]
    assert len(records) == 2
    assert records[0]["company"] == "Google"
    assert records[1]["industry"] == "Retail"

# Test to analyse missing values
def test_analyze_missing_values():
    column_names = ["company", "industry"]


    # check that industry column has two missing values
    records = [
        {"company": "Google", "industry": "Technology"},
        {"company": "Amazon", "industry": ""},
        {"company": "Microsoft", "industry": "N/A"}
    ]

    # recongnise both missing values correctly
    results = project.analyze_missing_values(column_names, records)

    assert results["company"] == 0
    assert results["industry"] == 2

# Test to analyze duplicates
def test_analyze_duplicates():
    column_names = ["company", "industry"]

    # check for 3 records
    # check if the google record has a duplicate
    records = [
        {"company": "Google", "industry": "Technology"},
        {"company": "Amazon", "industry": "Retail"},
        {"company": "Google", "industry": "Technology"}
    ]

    duplicate_count = project.analyze_duplicates(column_names, records)


    # check that duplicate occurrence is once
    assert duplicate_count == 1


# Test to analyze dates
def test_analyze_dates():
    column_names = ["company", "date"]

    records = [
        {"company": "Google", "date": "01/15/2024"},
        {"company": "Amazon", "date": "not-a-date"},
        {"company": "Microsoft", "date": ""}
    ]

    results = project.analyze_dates(column_names, records)


    # check that there is one valid date,
    # one invalid date and one missing date.
    assert results["column_found"] == True
    assert results["valid_count"] == 1
    assert results["invalid_count"] == 1
    assert results["missing_count"] == 1

# Test to analyze numeric values
def test_analyze_numeric_values():
    column_names = ["company", "employees"]

    records = [
        {"company": "Google", "employees": "100"},
        {"company": "Amazon", "employees": "200"},
        {"company": "Microsoft", "employees": "invalid"},
        {"company": "Apple", "employees": "-50"}
    ]

    results = project.analyze_numeric_values(column_names, records)


    # check that 3 valid values are numbers
    # one value is invalid and one valid number is -ve
    assert results["employees"]["valid_count"] == 3
    assert results["employees"]["invalid_count"] == 1
    assert results["employees"]["negative_count"] == 1

# Test to analyze numeric statistics
def test_analyze_numeric_statistics():
    column_names = ["company", "employees"]

    records = [
        {"company": "Google", "employees": "10"},
        {"company": "Amazon", "employees": "20"},
        {"company": "Microsoft", "employees": "30"}
    ]

    results = project.analyze_numeric_statistics(column_names, records)

    assert results["employees"]["minimum"] == 10
    assert results["employees"]["maximum"] == 30
    assert results["employees"]["average"] == 20
    assert results["employees"]["median"] == 20
    assert results["employees"]["total"] == 60

# Test to analyze data insights
def test_analyze_data_insights():
    column_names = ["company", "employees"]

    records = [
        {"company": "Google", "employees": "100"},
        {"company": "Amazon", "employees": "200"},
        {"company": "Google", "employees": "100"}
    ]

    missing_values = {
        "company": 0,
        "employees": 1
    }

    duplicate_count = 1

    numeric_results = {
        "employees": {
            "valid_count": 2,
            "invalid_count": 0,
            "negative_count": 0
        }
    }

    statistical_results = {
        "employees": {
            "minimum": 100,
            "maximum": 200,
            "average": 150,
            "median": 150,
            "total": 300
        }
    }

    insights, warnings = project.analyze_data_insights(
        column_names,
        records,
        missing_values,
        duplicate_count,
        numeric_results,
        statistical_results
    )

    assert len(insights) > 0
    assert len(warnings) > 0

    assert any("employees" in insight for insight in insights)
    assert any("duplicate" in warning for warning in warnings)

# Test to create missing values chart
def test_create_missing_values_chart():
    column_names = ["company", "industry"]

    missing_values = {
        "company": 0,
        "industry": 2
    }
    # check to see if chart func runs without error
    chart_image = project.create_missing_values_chart(
        column_names,
        missing_values
    )

    # return
    assert isinstance(chart_image, str)
    assert len(chart_image) > 0

# Test to create numeric distribution charts
def test_create_numeric_distribution_charts():
    numeric_results = {
        "employees": {
            "valid_count": 3,
            "invalid_count": 0,
            "negative_count": 0
        }
    }

    records = [
        {"employees": "10"},
        {"employees": "20"},
        {"employees": "30"}
    ]


    # check that a histogram is created for the numeric column.
    charts = project.create_numeric_distribution_charts(
        numeric_results,
        records
    )


    # check that The chart is returned under the correct column name
    # and the chart image data is not empty.
    assert "employees" in charts
    assert isinstance(charts["employees"], str)
    assert len(charts["employees"]) > 0

# Test to open homepage
def test_home():
    with project.app.test_client() as client:
        response = client.get("/")



    # check that the server responds with status code 200 (success).
    # check that the page contains the title "Data Detective".
    assert response.status_code == 200
    assert b"Data Detective" in response.data

# Test to analyze upload function
def test_analyze_upload():
    csv_data = (
        b"company,employees\n"
        b"Google,100\n"
        b"Amazon,200\n"
    )

    with project.app.test_client() as client:
        response = client.post(
            "/analyze",
            data={
                "csv_file": (io.BytesIO(csv_data), "test.csv")
            },
            content_type="multipart/form-data"
        )



    # check that the results page appears.
    # check that the uploaded filename is displayed.
    # check that the statistical summary appears.
    # check that the numeric distribution section appears.
    assert response.status_code == 200
    assert b"CSV Analysis Results" in response.data
    assert b"test.csv" in response.data
    assert b"Statistical Summary Report" in response.data
    assert b"Numeric Data Distribution" in response.data
