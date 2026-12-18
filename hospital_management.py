

import heapq
from datetime import datetime

patients = {}
doctors = {}
waiting_queue = []
priority_queue = []
treatment_history = []
priority_history = []

current_time = 0
arrival_counter = 0


def clock_text(minutes):
    """Display simulated minutes as HH:MM, starting at 09:00."""
    total = 9 * 60 + minutes
    return f"{(total // 60) % 24:02d}:{total % 60:02d}"


def add_doctor():
    doctor_id = input("Doctor ID: ").strip()
    if not doctor_id:
        print("Doctor ID cannot be empty.")
        return
    if doctor_id in doctors:
        print("This doctor ID already exists.")
        return

    name = input("Doctor name: ").strip()
    specialization = input("Specialization (e.g. Cardiology): ").strip().lower()
    duration_text = input("Treatment duration in minutes [10]: ").strip()
    duration = int(duration_text) if duration_text else 10

    if duration <= 0:
        print("Treatment duration must be greater than zero.")
        return

    doctors[doctor_id] = {
        "name": name,
        "specialization": specialization,
        "available_at": current_time,
        "duration": duration,
        "busy_with": None,
    }
    print(f"Doctor {name} added successfully.")


def add_patient():
    global arrival_counter

    patient_id = input("Patient ID: ").strip()
    if not patient_id:
        print("Patient ID cannot be empty.")
        return
    if patient_id in patients:
        print("This patient ID already exists.")
        return

    try:
        age = int(input("Age: "))
        severity = int(input("Severity (1 to 5, 5 = most critical): "))
    except ValueError:
        print("Age and severity must be numbers.")
        return

    if age < 0 or not 1 <= severity <= 5:
        print("Enter a valid age and severity from 1 to 5.")
        return

    specialization = input("Required specialization: ").strip().lower()
    arrival_counter += 1

    patients[patient_id] = {
        "age": age,
        "severity": severity,
        "specialization": specialization,
        "arrival_time": current_time,
        "arrival_order": arrival_counter,
        "status": "Waiting",
        "treatment_start": None,
        "treatment_end": None,
        "waiting_time": None,
        "priority": None,
    }
    waiting_queue.append(patient_id)
    print(f"Patient {patient_id} added at {clock_text(current_time)}.")


def calculate_priority(patient):
    waiting_time = current_time - patient["arrival_time"]
    age_bonus = 5 if patient["age"] > 65 or patient["age"] < 5 else 0
    return 10 * patient["severity"] + 2 * (waiting_time // 5) + age_bonus


def recalculate_priorities(show_changes=True):
    global priority_queue
    priority_queue = []

    for patient_id in waiting_queue:
        patient = patients[patient_id]
        if patient["status"] != "Waiting":
            continue

        old_priority = patient["priority"]
        new_priority = calculate_priority(patient)
        patient["priority"] = new_priority

        heapq.heappush(
            priority_queue,
            (-new_priority, patient["arrival_order"], patient_id)
        )

        if old_priority != new_priority:
            priority_history.append({
                "time": current_time,
                "patient_id": patient_id,
                "old": old_priority,
                "new": new_priority,
            })
            if show_changes:
                print(f"  Patient {patient_id}: priority {old_priority} -> {new_priority}")

    if show_changes:
        print("Priorities recalculated.")


def change_severity():
    patient_id = input("Patient ID: ").strip()
    if patient_id not in patients:
        print("Patient not found.")
        return

    patient = patients[patient_id]
    if patient["status"] != "Waiting":
        print("Only a waiting patient's severity can be changed.")
        return

    try:
        new_severity = int(input("New severity (1 to 5): "))
    except ValueError:
        print("Severity must be a number.")
        return

    if not 1 <= new_severity <= 5:
        print("Severity must be between 1 and 5.")
        return

    old_severity = patient["severity"]
    patient["severity"] = new_severity
    print(f"Severity changed from {old_severity} to {new_severity}.")
    recalculate_priorities()


def finish_treatments():
    """Free doctors whose simulated treatment has reached its end time."""
    for doctor_id, doctor in doctors.items():
        patient_id = doctor["busy_with"]
        if patient_id and doctor["available_at"] <= current_time:
            patient = patients[patient_id]
            patient["status"] = "Treated"
            patient["treatment_end"] = doctor["available_at"]
            patient["waiting_time"] = (
                patient["treatment_start"] - patient["arrival_time"]
            )
            treatment_history.append({
                "patient_id": patient_id,
                "doctor": doctor["name"],
                "start": patient["treatment_start"],
                "end": patient["treatment_end"],
            })
            print(
                f"Treatment completed: patient {patient_id}, "
                f"doctor {doctor['name']}."
            )
            doctor["busy_with"] = None


def assign_patients():
    """Assign the highest-priority eligible patient to an available doctor."""
    recalculate_priorities(show_changes=False)

    for doctor_id, doctor in doctors.items():
        if doctor["busy_with"] is not None:
            continue

        selected = None
        temporary = []
        while priority_queue:
            item = heapq.heappop(priority_queue)
            patient_id = item[2]
            patient = patients[patient_id]

            if patient["status"] != "Waiting":
                continue

            if patient["specialization"] == doctor["specialization"]:
                selected = patient_id
                break
            temporary.append(item)

        for item in temporary:
            heapq.heappush(priority_queue, item)

        if selected is not None:
            patient = patients[selected]
            patient["status"] = "In Treatment"
            patient["treatment_start"] = current_time
            doctor["busy_with"] = selected
            doctor["available_at"] = current_time + doctor["duration"]

            print(
                f"Assigned patient {selected} to Dr. {doctor['name']} "
                f"at {clock_text(current_time)} "
                f"(priority {patient['priority']})."
            )


def advance_time():
    global current_time
    try:
        minutes = int(input("Advance simulated time by how many minutes? "))
    except ValueError:
        print("Please enter a whole number.")
        return

    if minutes <= 0:
        print("Enter a number greater than zero.")
        return

    for _ in range(minutes):
        current_time += 1
        finish_treatments()

        if current_time % 5 == 0:
            print(f"\n--- Priority update at {clock_text(current_time)} ---")
            recalculate_priorities()

        assign_patients()

    print(f"Current simulated time: {clock_text(current_time)}")


def show_patients():
    if not patients:
        print("No patients registered.")
        return

    print("\nPATIENT LIST")
    print("-" * 88)
    print(f"{'ID':<12}{'Age':<6}{'Severity':<10}{'Specialization':<18}{'Priority':<10}{'Status'}")
    print("-" * 88)
    for patient_id, p in patients.items():
        priority = p["priority"] if p["priority"] is not None else "-"
        print(
            f"{patient_id:<12}{p['age']:<6}{p['severity']:<10}"
            f"{p['specialization']:<18}{str(priority):<10}{p['status']}"
        )


def show_doctors():
    if not doctors:
        print("No doctors registered.")
        return

    print("\nDOCTOR LIST")
    for doctor_id, d in doctors.items():
        status = f"Busy with {d['busy_with']}" if d["busy_with"] else "Available"
        print(
            f"{doctor_id}: Dr. {d['name']} | {d['specialization']} | "
            f"{status} | treatment duration: {d['duration']} min"
        )


def show_report():
    treated = [p for p in patients.values() if p["status"] == "Treated"]
    waiting = [p for p in patients.values() if p["status"] == "Waiting"]
    in_treatment = [p for p in patients.values() if p["status"] == "In Treatment"]

    print("\n========== HOSPITAL REPORT ==========")
    print("Current time:", clock_text(current_time))
    print("\nChronological treatment schedule:")
    if treatment_history:
        for item in sorted(treatment_history, key=lambda x: x["start"]):
            print(
                f"Patient {item['patient_id']} | Dr. {item['doctor']} | "
                f"{clock_text(item['start'])} - {clock_text(item['end'])}"
            )
    else:
        print("No treatment completed yet.")

    print("\nPatient-wise waiting time:")
    for patient_id, p in patients.items():
        if p["waiting_time"] is not None:
            print(f"Patient {patient_id}: {p['waiting_time']} minutes")
        elif p["treatment_start"] is not None:
            print(
                f"Patient {patient_id}: "
                f"{p['treatment_start'] - p['arrival_time']} minutes (in treatment)"
            )
        else:
            print(
                f"Patient {patient_id}: "
                f"{current_time - p['arrival_time']} minutes (still waiting)"
            )

    if treated:
        wait_values = [p["waiting_time"] for p in treated]
        print(f"\nAverage waiting time (treated patients): {sum(wait_values) / len(wait_values):.2f} minutes")
        print(f"Maximum waiting time (treated patients): {max(wait_values)} minutes")
    else:
        print("\nAverage waiting time: Not available (no completed treatment).")
        print("Maximum waiting time: Not available.")

    print("\nPatients remaining untreated:")
    if waiting or in_treatment:
        for patient_id, p in patients.items():
            if p["status"] in ("Waiting", "In Treatment"):
                print(f"{patient_id}: {p['status']}")
    else:
        print("None")

    print("\nHistory of changes in treatment priority:")
    if priority_history:
        for item in priority_history:
            old = item["old"] if item["old"] is not None else "new"
            print(
                f"{clock_text(item['time'])} | Patient {item['patient_id']}: "
                f"{old} -> {item['new']}"
            )
    else:
        print("No priority changes recorded.")
    print("=====================================")


def main():
    
    print(" DYNAMIC HOSPITAL EMERGENCY PATIENT MANAGEMENT")
    

    while True:
        print(f"\nCurrent simulated time: {clock_text(current_time)}")
        print("1. Add doctor")
        print("2. Add patient")
        print("3. Change severity of a waiting patient")
        print("4. Start treatment")
        print("5. View patients")
        print("6. View doctors")
        print("7. View final report")
        print("8. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_doctor()
        elif choice == "2":
            add_patient()
            recalculate_priorities(show_changes=False)
        elif choice == "3":
            change_severity()
        elif choice == "4":
            advance_time()
        elif choice == "5":
            show_patients()
        elif choice == "6":
            show_doctors()
        elif choice == "7":
            show_report()
        elif choice == "8":
            print("Thank you for using the system.")
            break
        else:
            print("Invalid choice. Please select 1 to 8.")


if __name__ == "__main__":
    main()
