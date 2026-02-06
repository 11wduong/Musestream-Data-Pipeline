"""Module to transform data for loading into the database."""

import pandas as pd
import glob
import json

# Global Functions


def read_csv_via_pandas(file_path: str) -> pd.DataFrame:
    """Reads a csv file and returns a pandas dataframe."""
    csv_df = pd.read_csv(file_path)
    return csv_df


def convert_data_to_csv(data_frame: pd.DataFrame, file_path: str) -> None:
    """Converts manipulated master dataframes to csv for upload."""
    data_frame.to_csv(f'{file_path}', index=False)

# Combine Files Section


def combine_hist_data_csv_files(input_file_path: str, output_file_path: str) -> None:
    """Combines all hist_data csv files into one csv file and puts into master data folder."""
    # Put all target files in a list for looping
    csv_files = glob.glob(input_file_path)

    # Looping through each file in 'files' list via list comprehension.
    # Reads (pd.read_csv()) then concat (pd.concat()) all the csv files together.
    # 'ignore_index = True' as the indexes on these files don't have meaning. We don't need to keep their index in relation to file.
    combined_df = pd.concat([pd.read_csv(f)
                            for f in csv_files], ignore_index=True)

    # Making new combined data csv file.
    # `index=False` prevents writing the DataFrame index as a column
    combined_df.to_csv(
        output_file_path, index=False)


def combine_json_exhibition_files(input_file_path: str, output_file_path: str) -> None:
    """Combines all exhibition json files into one csv file and puts into master data folder."""
    # Grab all json files that have 'lmnh_exhibition_' prefix via glob.
    json_files = glob.glob(input_file_path)

    # Loop through, load and append all json files to df_list
    json_df_list = []
    for file in json_files:
        with open(file, 'r') as f:
            data = json.load(f)

        # Convert single dictionary to DataFrame (one row) - Square brackets needed
        # [data] wraps the json dictionary in brackets to form a list
        # list[dict] is correct format for pandas
        json_df = pd.DataFrame([data])

        json_df_list.append(json_df)

    # Concat - Ref 'Combining Data CSV Files' for more info.
    combined_json_df = pd.concat(json_df_list, ignore_index=True)

    # Convert date strings to datetime objects
    combined_json_df['START_DATE'] = pd.to_datetime(
        combined_json_df['START_DATE'],
        format='%d/%m/%y'
    )

    # Make csv file with all data - Ditto as above for more info.
    combined_json_df.to_csv(
        output_file_path, index=False)

# Master Data Section


def manipulate_floor_column_for_upload(exhib_df: pd.DataFrame) -> pd.DataFrame:
    """Transform the floor columns for upload"""

    # Floor column in exhibit dataframe filtered by unique values and sorted from pandas
    floor_column_values = exhib_df['FLOOR'].sort_values().unique()

    data = floor_column_values

    floor_df = pd.DataFrame(
        {'floor_id': range(1, len(data)+1), 'floor_name': data})

    return floor_df


def manipulate_department_column_for_upload(exhib_df: pd.DataFrame) -> pd.DataFrame:
    """Transform the department columns for upload"""

    # Department column in exhibit dataframe filtered by unique values and sorted from pandas
    floor_column_values = exhib_df['DEPARTMENT'].sort_values().unique()

    data = floor_column_values

    dep_df = pd.DataFrame(
        {'department_id': range(1, len(data)+1), 'department_name': data})

    return dep_df


# Exhibition Data Section


def convert_exhibition_floor_column_to_floor_id(floor_df, exhib_df) -> pd.DataFrame:
    """Convert FLOOR column values to floor_id based on floor_df"""
    floor_mappings = floor_df.reset_index().set_index('floor_name')[
        'floor_id'].to_dict()

    exhib_df_copy = exhib_df.copy()
    exhib_df_copy['floor_id'] = exhib_df_copy['FLOOR'].map(floor_mappings)

    edited_exhib_floor_df = exhib_df_copy.drop(columns=['FLOOR'])

    return edited_exhib_floor_df


def convert_exhibition_department_column_to_department_id(dep_df, exhib_df) -> pd.DataFrame:
    """Convert DEPARTMENT column values to department_id based on dep_df"""
    department_mappings = dep_df.reset_index().set_index('department_name')[
        'department_id'].to_dict()

    department_mappings

    exhib_df['department_id'] = exhib_df['DEPARTMENT'].map(department_mappings)

    exhib_df = exhib_df.drop(columns=['DEPARTMENT'])

    exhib_df['EXHIBITION_ID'] = exhib_df['EXHIBITION_ID'].apply(
        lambda x: x[-2:]).astype(int)

    exhib_df['START_DATE'] = pd.to_datetime(
        exhib_df['START_DATE'],
        format='%Y-%m-%d'
    )

    exhib_df_reordered = exhib_df.iloc[:, [
        1, 0, 3, 5, 4, 2]].sort_values(['EXHIBITION_ID'])

    exhib_df_reordered.columns = ['exhibition_id',
                                  'exhibition_name', 'exhibition_description', 'department_id', 'floor_id', 'exhibition_start_date']

    edited_exhib_floor_df = exhib_df_reordered

    return edited_exhib_floor_df


# Rating/ Request Master Data Section


def create_rating_dataframe() -> pd.DataFrame:
    """Creates a pandas rating dataframe for upload."""
    rating_value = [0, 1, 2, 3, 4]

    rating_description = ['Terrible', 'Bad', 'Neutral', 'Good', 'Amazing']

    rating_df = pd.DataFrame({
        'rating_value': rating_value,
        'rating_description': rating_description
    })

    return rating_df


def create_request_dataframe() -> pd.DataFrame:
    """Creates a pandas request dataframe for upload."""
    request_value = [0, 1]

    request_description = ['assistance', 'emergency']

    request_df = pd.DataFrame({
        'request_value': request_value,
        'request_description': request_description
    })

    return request_df

# Hist Data Section


def clean_hist_data(hist_dt_df: pd.DataFrame) -> pd.DataFrame:
    """Cleans hist data for upload"""
    hist_dt_df['at'] = pd.to_datetime(
        hist_dt_df['at'], format='%Y-%m-%d %H:%M:%S')

    cleaned_hist_dt_df = hist_dt_df
    return cleaned_hist_dt_df


# Rating Data Section

def extract_rating_data(cleaned_hist_dt_df: pd.DataFrame) -> pd.DataFrame:
    """Extracts relevant data from cleaned hist data relevant to ratings"""
    rating_data = cleaned_hist_dt_df[cleaned_hist_dt_df['val'] != -1]
    return rating_data


def clean_rating_data(rating_data: pd.DataFrame) -> pd.DataFrame:
    """Cleans rating data for upload"""
    cleaned_rating_data = rating_data.drop(columns=['type'])

    cleaned_rating_data.columns = ['event_at', 'exhibition_id', 'rating_id']

    cleaned_rating_data['rating_id'] = cleaned_rating_data['rating_id'].apply(
        lambda x: x + 1)

    cleaned_rating_data_reordered = cleaned_rating_data.iloc[:, [1, 2, 0]]

    return cleaned_rating_data_reordered


# Request Data Section

def extract_request_data(cleaned_hist_dt_df: pd.DataFrame) -> pd.DataFrame:
    """Extracts relevant data from cleaned hist data relevant to requests"""
    request_data = cleaned_hist_dt_df[cleaned_hist_dt_df['val']
                                      == -1].reset_index(drop=True)
    return request_data


def clean_request_data(request_data: pd.DataFrame) -> pd.DataFrame:
    """Cleans request data for upload"""

    cleaned_request_data = request_data.copy()

    cleaned_request_data['type'] = cleaned_request_data['type'].astype(int)

    cleaned_request_data = cleaned_request_data.drop(columns=['val'])
    cleaned_request_data.columns = ['event_at', 'exhibition_id', 'request_id']

    cleaned_request_data_reordered = cleaned_request_data.iloc[:, [1, 2, 0]]

    cleaned_request_data_reordered['request_id'] = cleaned_request_data_reordered['request_id'].apply(
        lambda x: x + 1)

    return cleaned_request_data_reordered
