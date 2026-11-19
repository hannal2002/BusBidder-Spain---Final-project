# BusBidder Spain
## Project information
- Course: ACIT4420 Problem-solving with scripting
- Student name: Hanna Linnea Østern
- Student number: s385548
- Repository: [GitHub repo](https://github.com/hannal2002/BusBidder-Spain---Final-project)

## Project description
This project is a modular Python application which filter and ranks competing bus offers based on the requirements and preferences of an individual traveler. 

## Project structure
The project is divided into several Python modules with different responsibilities. main.py handles user input and connects the other modules, while models.py defines the application's classes. The data_reader.py module reads and validates data, filtering.py filter offers, and ranking.py ranks the remaining offers. The booking.py module handles the booking process. 
The data folder contains four CSV files: bookings.csv, company.csv, destination.csv and offers.csv. The booking files stores confirmed bookings, while the other files contain the data used by the application. The tests folder contains the unit tests, while app.log records important events and errors.

## Data and validation
The application reads company, destination and offer data from CSV files. Invalid records are skipped, and errors are recorded in app.log. 

## Filtering and ranking
Offers are filtered based on mandatory travel requirements. The remaining offers are ranked using four weighted criteria: price, duration, departure time and ticket flexibility. The user selects one of three traveler profiles to determine the weights. 

## Booking
The user can select an offer and create a simulated booking. Bookings are saved in bookings.csv, and available seats are updated. 

## Running the program
Run the following command:
python main.py

## Requirements
- Python 3.14.6
- No external dependencies required. Python standard library.

## Tests
Four unittests covering normal, invalid, missing-data and boundary cases. 
Run the tests with:
python -m unittest discover -s tests -v

## Known limitations
- The application uses three predefined traveller profiles rather than allowing custom weights.
- Journey lasting 24 hours or longer are not fully supported.
- Some invalid user inputs are not handled consistently.
- The recommended explanations are simplified.
- More limitations in report.

## AI usage
AI tools were used to support decision when planning, code development, creation of synthetic data, debugging and reviewing the project documentation. This is further discussed in the report. 