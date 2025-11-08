import pandas as pd
import os
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'pass',
    'database': 'hospital_db'
}

def get_mysql_connection():
    """Establish connection to MySQL database"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"\nError connecting to MySQL: {e}")
        return None

def load_data():
    df = pd.read_csv('appointments.csv')
    return df
    
def display_menu():
    print("\n" + "="*50)
    print("APPOINTMENT MANAGEMENT SYSTEM")
    print("="*50)
    print("1. View all appointments")
    print("2. View appointments by status")
    print("3. View appointments by doctor")
    print("4. View appointments by reason")
    print("5. Search appointment by ID")
    print("6. View appointment statistics")
    print("7. View appointments by date range")
    print("8. Count appointments by status")
    print("9. Add new appointment")
    print("10. Edit existing appointment")
    print("11. Exit")
    print("="*50)

def view_all_appointments(df):
    print("\n--- ALL APPOINTMENTS ---")
    print(df.to_string(index=False))
    print(f"\nTotal appointments: {len(df)}")

def view_by_status(df):
    print("\nAvailable statuses:")
    statuses = df['status'].unique()
    for i, status in enumerate(statuses, 1):
        print(f"{i}. {status}")
    
    choice = input("\nEnter status number: ")
    try:
        status_idx = int(choice) - 1
        if 0 <= status_idx < len(statuses):
            selected_status = statuses[status_idx]
            filtered_df = df[df['status'] == selected_status]
            print(f"\n--- APPOINTMENTS WITH STATUS: {selected_status} ---")
            print(filtered_df.to_string(index=False))
            print(f"\nTotal: {len(filtered_df)} appointments")
        else:
            print("Invalid choice!")
    except:
        print("Invalid input!")

def view_by_doctor(df):
    print("\nAvailable doctors:")
    doctors = sorted(df['doctor_id'].unique())
    for i, doctor in enumerate(doctors, 1):
        count = len(df[df['doctor_id'] == doctor])
        print(f"{i}. {doctor} ({count} appointments)")
    
    choice = input("\nEnter doctor number: ")
    try:
        doctor_idx = int(choice) - 1
        if 0 <= doctor_idx < len(doctors):
            selected_doctor = doctors[doctor_idx]
            filtered_df = df[df['doctor_id'] == selected_doctor]
            print(f"\n--- APPOINTMENTS FOR DOCTOR: {selected_doctor} ---")
            print(filtered_df.to_string(index=False))
            print(f"\nTotal: {len(filtered_df)} appointments")
        else:
            print("Invalid choice!")
    except:
        print("Invalid input!")

def view_by_reason(df):
    print("\nAvailable reasons:")
    reasons = sorted(df['reason_for_visit'].unique())
    for i, reason in enumerate(reasons, 1):
        count = len(df[df['reason_for_visit'] == reason])
        print(f"{i}. {reason} ({count} appointments)")
    
    choice = input("\nEnter reason number: ")
    try:
        reason_idx = int(choice) - 1
        if 0 <= reason_idx < len(reasons):
            selected_reason = reasons[reason_idx]
            filtered_df = df[df['reason_for_visit'] == selected_reason]
            print(f"\n--- APPOINTMENTS FOR REASON: {selected_reason} ---")
            print(filtered_df.to_string(index=False))
            print(f"\nTotal: {len(filtered_df)} appointments")
        else:
            print("Invalid choice!")
    except:
        print("Invalid input!")

def search_by_id(df):
    appointment_id = input("\nEnter appointment ID (e.g., A001): ").strip().upper()
    result = df[df['appointment_id'] == appointment_id]
    
    if not result.empty:
        print(f"\n--- APPOINTMENT DETAILS ---")
        for col in result.columns:
            print(f"{col}: {result[col].values[0]}")
    else:
        print(f"No appointment found with ID: {appointment_id}")

def view_statistics(df):
    print("\n" + "="*50)
    print("APPOINTMENT STATISTICS")
    print("="*50)
    
    print("\n1. Status Distribution:")
    status_counts = df['status'].value_counts()
    for status, count in status_counts.items():
        percentage = (count / len(df)) * 100
        print(f"   {status}: {count} ({percentage:.1f}%)")
    
    print("\n2. Reason for Visit Distribution:")
    reason_counts = df['reason_for_visit'].value_counts()
    for reason, count in reason_counts.items():
        percentage = (count / len(df)) * 100
        print(f"   {reason}: {count} ({percentage:.1f}%)")
    
    print("\n3. Doctor Workload:")
    doctor_counts = df['doctor_id'].value_counts().sort_index()
    for doctor, count in doctor_counts.items():
        print(f"   {doctor}: {count} appointments")
    
    print("\n4. Patient Visit Frequency (Top 10):")
    patient_counts = df['patient_id'].value_counts().head(10)
    for patient, count in patient_counts.items():
        print(f"   {patient}: {count} visits")
    
    print(f"\n5. Total Appointments: {len(df)}")
    print(f"6. Total Unique Patients: {df['patient_id'].nunique()}")
    print(f"7. Total Unique Doctors: {df['doctor_id'].nunique()}")

def view_by_date_range(df):
    print("\nEnter date range (YYYY-MM-DD format):")
    start_date = input("Start date: ").strip()
    end_date = input("End date: ").strip()
    
    try:
        df['appointment_date'] = pd.to_datetime(df['appointment_date'])
        filtered_df = df[(df['appointment_date'] >= start_date) & 
                        (df['appointment_date'] <= end_date)]
        
        if not filtered_df.empty:
            print(f"\n--- APPOINTMENTS FROM {start_date} TO {end_date} ---")
            print(filtered_df.sort_values('appointment_date').to_string(index=False))
            print(f"\nTotal: {len(filtered_df)} appointments")
        else:
            print(f"No appointments found in the specified date range.")
    except Exception as e:
        print(f"Error: {e}")
        print("Please use YYYY-MM-DD format")

def count_by_status(df):
    print("\n--- APPOINTMENT COUNT BY STATUS ---")
    status_counts = df['status'].value_counts().sort_values(ascending=False)
    
    print("\n{:<15} {:<10}".format("Status", "Count"))
    print("-" * 25)
    for status, count in status_counts.items():
        print("{:<15} {:<10}".format(status, count))
    
    print(f"\nTotal: {len(df)} appointments")

def add_new_appointment(df):
    print("\n" + "="*50)
    print("ADD NEW APPOINTMENT")
    print("="*50)

    # searching all existing records in dataset
    existing_ids = df['appointment_id'].str.extract(r'A(\d+)')[0].astype(int)
    # creating a new appointment id
    new_id_num = existing_ids.max() + 1
    new_appointment_id = f"A{new_id_num:03d}"
    
    print(f"\nNew Appointment ID: {new_appointment_id}")

    # asking user for patient id
    patient_id = input("Enter Patient ID (e.g., P001): ").strip().upper()
    

    # printing the available doctors and asking user to select one
    print("\nAvailable Doctors:")
    doctors = sorted(df['doctor_id'].unique())
    for i, doctor in enumerate(doctors, 1):
        print(f"{i}. {doctor}")
    doctor_choice = input("Enter doctor number: ").strip()
    try:
        doctor_idx = int(doctor_choice) - 1
        if 0 <= doctor_idx < len(doctors):
            doctor_id = doctors[doctor_idx]
        else:
            print("Invalid doctor choice. Using D001 as default.")
            doctor_id = "D001"
    except :
        print("Invalid input. Using D001 as default.")
        doctor_id = "D001"
    

    appointment_date = input("Enter Appointment Date (DD-MM-YYYY): ").strip()
    appointment_time = input("Enter Appointment Time (HH:MM:SS): ").strip()
    
    print("\nAvailable Reasons for Visit:")
    reasons = sorted(df['reason_for_visit'].unique())
    for i, reason in enumerate(reasons, 1):
        print(f"{i}. {reason}")
    reason_choice = input("Enter reason number: ").strip()
    try:
        reason_idx = int(reason_choice) - 1
        if 0 <= reason_idx < len(reasons):
            reason_for_visit = reasons[reason_idx]
        else:
            print("Invalid reason choice. Using Consultation as default.")
            reason_for_visit = "Consultation"
    except :
        print("Invalid input. Using Consultation as default.")
        reason_for_visit = "Consultation"
    
    print("\nAvailable Statuses:")
    statuses = sorted(df['status'].unique())
    for i, status in enumerate(statuses, 1):
        print(f"{i}. {status}")
    status_choice = input("Enter status number: ").strip()
    try:
        status_idx = int(status_choice) - 1
        if 0 <= status_idx < len(statuses):
            status = statuses[status_idx]
        else:
            print("Invalid status choice. Using Scheduled as default.")
            status = "Scheduled"
    except :
        print("Invalid input. Using Scheduled as default.")
        status = "Scheduled"
    
    new_record = {
        'appointment_id': new_appointment_id,
        'patient_id': patient_id,
        'doctor_id': doctor_id,
        'appointment_date': appointment_date,
        'appointment_time': appointment_time,
        'reason_for_visit': reason_for_visit,
        'status': status
    }
    
    print("\n--- NEW APPOINTMENT DETAILS ---")
    for key, value in new_record.items():
        print(f"{key}: {value}")
    
    confirm = input("\nSave this appointment? (yes/no): ").strip().lower()
    
    if confirm in ['yes', 'y']:
        try:
            new_df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
            new_df.to_csv('appointments.csv', index=False)
            
            connection = get_mysql_connection()
            if connection:
                cursor = connection.cursor()
                insert_query = """
                INSERT INTO appointments 
                (appointment_id, patient_id, doctor_id, appointment_date, 
                 appointment_time, reason_for_visit, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                cursor.execute(insert_query, (
                    new_appointment_id, patient_id, doctor_id, 
                    appointment_date, appointment_time, reason_for_visit, status
                ))
                connection.commit()
                cursor.close()
                connection.close()
                print("\nAppointment added successfully to CSV and MySQL!")
            else:
                print("\nAppointment added to CSV only (MySQL connection failed).")
            
            print(f"Appointment ID: {new_appointment_id}")
            return new_df
        except Exception as e:
            print(f"\n Error saving appointment: {e}")
            return df
    else:
        print("\n Appointment not saved.")
        return df

def edit_appointment(df):
    print("\n" + "="*50)
    print("EDIT EXISTING APPOINTMENT")
    print("="*50)
    
    appointment_id = input("\nEnter Appointment ID to edit (e.g., A001): ").strip().upper()
    
    if appointment_id not in df['appointment_id'].values:
        print(f"\n Appointment ID {appointment_id} not found!")
        return df
    
    appointment = df[df['appointment_id'] == appointment_id].iloc[0]
    print("\n--- CURRENT APPOINTMENT DETAILS ---")
    for col in df.columns:
        print(f"{col}: {appointment[col]}")
    
    print("\n--- EDIT OPTIONS ---")
    print("1. Edit Patient ID")
    print("2. Edit Doctor ID")
    print("3. Edit Appointment Date")
    print("4. Edit Appointment Time")
    print("5. Edit Reason for Visit")
    print("6. Edit Status")
    print("7. Cancel editing")
    
    edit_choice = input("\nWhat would you like to edit? (1-7): ").strip()
    
    idx = df[df['appointment_id'] == appointment_id].index[0]
    field_updated = None
    new_value = None
    
    if edit_choice == '1':
        new_patient_id = input(f"Current Patient ID: {appointment['patient_id']}\nEnter new Patient ID: ").strip().upper()
        df.at[idx, 'patient_id'] = new_patient_id
        field_updated = 'patient_id'
        new_value = new_patient_id
        print(f"\n Patient ID updated to: {new_patient_id}")
        
    elif edit_choice == '2':
        print("\nAvailable Doctors:")
        doctors = sorted(df['doctor_id'].unique())
        for i, doctor in enumerate(doctors, 1):
            print(f"{i}. {doctor}")
        doctor_choice = input(f"\nCurrent Doctor: {appointment['doctor_id']}\nEnter doctor number: ").strip()
        try:
            doctor_idx = int(doctor_choice) - 1
            if 0 <= doctor_idx < len(doctors):
                df.at[idx, 'doctor_id'] = doctors[doctor_idx]
                field_updated = 'doctor_id'
                new_value = doctors[doctor_idx]
                print(f"\n Doctor updated to: {doctors[doctor_idx]}")
            else:
                print("Invalid choice. No changes made.")
                return df
        except:
            print("Invalid input. No changes made.")
            return df
            
    elif edit_choice == '3':
        new_date = input(f"Current Date: {appointment['appointment_date']}\nEnter new date (DD-MM-YYYY): ").strip()
        df.at[idx, 'appointment_date'] = new_date
        field_updated = 'appointment_date'
        new_value = new_date
        print(f"\n Appointment date updated to: {new_date}")
        
    elif edit_choice == '4':
        new_time = input(f"Current Time: {appointment['appointment_time']}\nEnter new time (HH:MM:SS): ").strip()
        df.at[idx, 'appointment_time'] = new_time
        field_updated = 'appointment_time'
        new_value = new_time
        print(f"\n Appointment time updated to: {new_time}")
        
    elif edit_choice == '5':
        print("\nAvailable Reasons:")
        reasons = sorted(df['reason_for_visit'].unique())
        for i, reason in enumerate(reasons, 1):
            print(f"{i}. {reason}")
        reason_choice = input(f"\nCurrent Reason: {appointment['reason_for_visit']}\nEnter reason number: ").strip()
        try:
            reason_idx = int(reason_choice) - 1
            if 0 <= reason_idx < len(reasons):
                df.at[idx, 'reason_for_visit'] = reasons[reason_idx]
                field_updated = 'reason_for_visit'
                new_value = reasons[reason_idx]
                print(f"\n Reason updated to: {reasons[reason_idx]}")
            else:
                print("Invalid choice. No changes made.")
                return df
        except:
            print("Invalid input. No changes made.")
            return df
            
    elif edit_choice == '6':
        print("\nAvailable Statuses:")
        statuses = sorted(df['status'].unique())
        for i, status in enumerate(statuses, 1):
            print(f"{i}. {status}")
        status_choice = input(f"\nCurrent Status: {appointment['status']}\nEnter status number: ").strip()
        try:
            status_idx = int(status_choice) - 1
            if 0 <= status_idx < len(statuses):
                df.at[idx, 'status'] = statuses[status_idx]
                field_updated = 'status'
                new_value = statuses[status_idx]
                print(f"\n Status updated to: {statuses[status_idx]}")
            else:
                print("Invalid choice. No changes made.")
                return df
        except :
            print("Invalid input. No changes made.")
            return df
            
    elif edit_choice == '7':
        print("\n Editing cancelled.")
        return df
    else:
        print("\n Invalid choice. No changes made.")
        return df
    
    confirm = input("\nSave changes? (yes/no): ").strip().lower()
    if confirm in ['yes', 'y']:
        try:
            df.to_csv('appointments.csv', index=False)
            
            if field_updated:
                connection = get_mysql_connection()
                if connection:
                    cursor = connection.cursor()
                    update_query = f"UPDATE appointments SET {field_updated} = %s WHERE appointment_id = %s"
                    cursor.execute(update_query, (new_value, appointment_id))
                    connection.commit()
                    cursor.close()
                    connection.close()
                    print("\n Changes saved successfully to CSV and MySQL!")
                else:
                    print("\n Changes saved to CSV only (MySQL connection failed).")
            else:
                print("\n Changes saved to CSV!")
        except Exception as e:
            print(f"\n Error saving changes: {e}")
    else:
        print("\n Changes not saved.")
    
    return df

def main():
    df = load_data()
    
    if df is None:
        return
    
    while True:
        display_menu()
        choice = input("\nEnter your choice (1-11): ").strip()
        
        if choice == '1':
            view_all_appointments(df)
        elif choice == '2':
            view_by_status(df)
        elif choice == '3':
            view_by_doctor(df)
        elif choice == '4':
            view_by_reason(df)
        elif choice == '5':
            search_by_id(df)
        elif choice == '6':
            view_statistics(df)
        elif choice == '7':
            view_by_date_range(df)
        elif choice == '8':
            count_by_status(df)
        elif choice == '9':
            df = add_new_appointment(df)
        elif choice == '10':
            df = edit_appointment(df)
        elif choice == '11':
            print("\nThank you for using the Appointment Management System!")
            print("Goodbye!")
            break
        else:
            print("\nInvalid choice! Please enter a number between 1 and 11.")
        
        input("\nPress Enter to continue...")
        os.system('cls')

main()