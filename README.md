# KPM Resource Booking

A command-line booking system for college rooms and labs, written in Python. Made for an Algorithm Analysis and Design assignment (CSC1443).

## Features

- Sign in as a student, lecturer or admin
- Book a room in 30-minute slots, with capacity and daily limit checks
- Get other times or rooms suggested when a slot is taken
- Send priority requests, which an admin can approve to override a normal booking
- View and cancel bookings

Bookings are kept in memory, so they reset when you close the program.

## Run it

You need Python 3. There is nothing to install.

```bash
python booking.py
```

Demo user IDs: `S001`, `S002` (students), `L001`, `L002` (lecturers), `A001` (admin).
