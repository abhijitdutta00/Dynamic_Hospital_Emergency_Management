Title :
Dynamic Hospital Emergency Patient Management
Project Description : 

The Dynamic Hospital Emergency Patient Management System is a Python-based console application designed to manage emergency patients in a hospital efficiently. The system prioritizes patients based on their medical severity, waiting time, and age, ensuring that patients who require urgent medical attention receive treatment first.

The project uses a Priority Queue (Heap Data Structure) to dynamically manage patient priorities and assign patients to available doctors according to their specializations.

It also simulates treatment duration, doctor availability, patient waiting times, and treatment completion using a simulated hospital clock starting at 09:00 AM.

How to run:
1. Open this folder in VS Code.
2. Open the terminal.
3. Run: python hospital_management.py

Features:
- Add doctors and their specializations.
- Register patients with age and severity.
- Calculate and update patient priorities.
- Assign eligible patients to available doctors.
- Change the severity of waiting patients.
- Simulate treatment completion.
- Display waiting times and a final report.

Data structures:
- Queue: stores patient IDs in arrival order.
- Priority queue: uses Python heapq.
- Dictionaries: store patient and doctor records.

No external libraries are required. This is an educational simulation.
