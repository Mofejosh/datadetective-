# Data Detective

#### Video Demo:  <https://youtu.be/6pEMhqG1gLY?si=NBfEPfBiRJpRfQ_A>


## Project Description

    Data Detective is a web-based CSV data quality analysis tool built with Python and libraries such as Flask and Matplotlib.

    It helps users investigate CSV files by identifying missing values, duplicate records, invalid data, and numeric patterns. It also generates charts and statistical summaries to make the results easier to understand.

## Features

1. It finds missing entries in uploaded CSV files.
2. It checks for duplicated records in the dataset.
3. It examines date fields and identifies invalid date  values.
4. It recognizes columns containing numerical data and flags invalid numeric values.
5. It provides statistical information such as minimum, maximum, mean, median, and total.
6. It highlights insights in the data and points out possible data quality problems.
7. It generates visual charts to display missing information and the distribution of numerical values.
8. It provides a simple browser interface for uploading and analyzing CSV files.

## Installation and Setup instructions

1. Clone or download the project repository.
2. Open a terminal in the project folder.
3. Install the required Python packages by running:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the application by running:

   ```bash
   python project.py
   ```

5. Open the application in your web browser using the
   local address displayed in the terminal.

## How to Use

1. Open the application in your web browser.
2. Select a CSV file from your computer.
3. Upload the file for analysis.
4. Review the results, including missing values,
   duplicate records, date validation, and numerical data.
5. Explore the charts and statistical summaries to
   better understand the dataset.

## Testing

    The Application includes automated tests written with pytest to check if its main functions all work correctly.

    To run the tests, On your terminal you have to enter:


    ```bash
    pytest -v
    ```

    The project currently includes 11 tests covering CSV reading, missing value detection, duplicate detection, date validation, numeric analysis, statistical calculations, data insights, chart generation, and web application routes.

## Project Files

The project is organized into several files, with each one responsible for a different part of the application.

- **project.py:** This is the main Python file. It contains the functions responsible for reading CSV files, detecting missing values, identifying duplicate records, validating dates and numerical data, calculating statistics, identifying data insights, and generating charts. It also contains the Flask routes that connect the analysis functions to the web application.

- **test_project.py:** This file contains 11 automated tests written using pytest. These tests check the different analysis functions, chart generation, and web application routes to make sure they work correctly.

- **requirements.txt:** This file lists the external Python libraries needed to run the project, including Flask, Matplotlib, and pytest.

- **templates/index.html:** This file contains the HTML template used for the application's homepage and CSV upload interface.


## Design Choices

I chose to build Data Detective  because I understand what it means for a data analyst to have clean data, so  I wanted users to be able get raw data analysed for easy cleaning  rather than having to use the command line.

I used separate Python functions for the different analysis tasks instead of putting all the code into one large function. This made the project easier to organize, understand, maintain, and test.

I chose Matplotlib to generate charts because visual representations make it easier to understand missing values and numerical data distributions.

I also used pytest to create automated tests. This allowed me to check individual functions and application routes instead of relying only on manually uploading CSV files to see whether the application worked.

One important design decision was to make Data Detective a general-purpose CSV analysis tool rather than limiting it to one particular type of dataset. This allows it to be used with different datasets, as demonstrated by testing it with files downloaded from Kaggle.
