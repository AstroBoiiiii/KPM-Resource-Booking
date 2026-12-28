# KPM Resource Bookings System

# Data Storage
bookings = []
users = {
    'S001': {'name': 'Student One', 'type': 'student'},
    'S002': {'name': 'Student Two', 'type': 'student'},
    'L001': {'name': 'Lecturer One', 'type': 'lecturer'},
    'L002': {'name': 'Lecturer Two', 'type': 'lecturer'},
    'A001': {'name': 'Admin User', 'type': 'admin'}
}
current_user = None
pending_priority_requests = []

resources = {
    'room1': {'name': 'Discussion Room A', 'capacity': 8, 'features': ['TV', 'Whiteboard']},
    'room2': {'name': 'Discussion Room B', 'capacity': 12, 'features': ['Projector', 'Whiteboard']},
    'lab1': {'name': 'Computer Lab', 'capacity': 20, 'features': ['Computers', 'Projector']},
    'music1': {'name': 'Music Room', 'capacity': 6, 'features': ['Piano', 'Sound System']},
}

time_slots = ['9:00AM', '9:30AM', '10:00AM', '10:30AM', '11:00AM', '11:30AM',
              '12:00PM', '12:30PM', '1:00PM', '1:30PM', '2:00PM', '2:30PM',
              '3:00PM', '3:30PM', '4:00PM', '4:30PM', '5:00PM', '5:30PM']

def login():
    """User login function"""
    global current_user
    print("=== LOGIN ===")
    print("Available User IDs: S001, S002 (Students), L001, L002 (Lecturers), A001 (Admin)")
    user_id = input("Enter User ID (S001/L001/A001): ").upper()
    
    if user_id in users:
        current_user = {'id': user_id, 'name': users[user_id]['name'], 'type': users[user_id]['type']}
        print(f"Welcome {current_user['name']} ({current_user['type'].title()})")
        return True
    else:
        print("Invalid User ID")
        return False

def logout():
    """User logout function"""
    global current_user
    if current_user:
        print(f"Goodbye {current_user['name']}")
        current_user = None
    else:
        print("No user logged in")

def display_resources():
    """Display all available resources"""
    print("\n=== AVAILABLE RESOURCES ===")
    for resource_id, details in resources.items():
        print(f"ID: {resource_id}")
        print(f"Name: {details['name']}")
        print(f"Capacity: {details['capacity']}")
        print(f"Features: {', '.join(details['features'])}")
        print("-" * 30)

def display_time_slots():
    """Display all time slots"""
    print("\n=== TIME SLOTS ===")
    for i, slot in enumerate(time_slots, 1):
        print(f"{i}. {slot}")

def display_current_bookings():
    """Display current bookings"""
    print("\n=== CURRENT BOOKINGS ===")
    approved_bookings = [b for b in bookings if b['status'] == 'approved']
    overridden_bookings = [b for b in bookings if b['status'] == 'overridden']
    
    if not approved_bookings:
        print("No active bookings found.")
    else:
        print("ACTIVE BOOKINGS:")
        for booking in approved_bookings:
            print(f"Resource: {resources[booking['resource']]['name']}")
            print(f"Time: {booking['time_slot']}")
            print(f"User: {booking['user_name']} ({booking['user_id']})")
            print(f"Purpose: {booking['purpose']}")
            print(f"Users: {booking['expected_users']}")
            print(f"Priority: {'Yes' if booking['is_priority'] else 'No'}")
            print("-" * 30)
    
    if overridden_bookings:
        print("\nOVERRIDDEN BOOKINGS:")
        for booking in overridden_bookings:
            print(f"Resource: {resources[booking['resource']]['name']}")
            print(f"Time: {booking['time_slot']}")
            print(f"User: {booking['user_name']} ({booking['user_id']})")
            print(f"Purpose: {booking['purpose']}")
            print(f"Status: OVERRIDDEN BY PRIORITY REQUEST")
            print("-" * 30)

def check_capacity(resource_id, expected_users):
    """Check if resource can accommodate expected users"""
    if not expected_users or expected_users == '':
        return True
    try:
        return int(expected_users) <= resources[resource_id]['capacity']
    except:
        return False

def check_daily_limit(user_id):
    """Check if user has reached daily booking limit (2 hours = 4 slots)"""
    user_bookings = [b for b in bookings if b['user_id'] == user_id and b['status'] == 'approved']
    return len(user_bookings) < 4

def is_slot_available(resource_id, time_slot):
    """Check if resource is available at given time slot"""
    for booking in bookings:
        if (booking['resource'] == resource_id and 
            booking['time_slot'] == time_slot and 
            booking['status'] == 'approved'):
            return False
    return True

def find_alternative(resource_id, time_slot, expected_users):
    """Find alternative time slot or resource"""
    alternatives = []
    
    # Try alternative time slots for same resource
    for slot in time_slots:
        if slot != time_slot and is_slot_available(resource_id, slot):
            alternatives.append({'resource': resource_id, 'time_slot': slot, 'type': 'time'})
    
    # Try alternative resources for same time slot
    for res_id, res_info in resources.items():
        if res_id != resource_id and is_slot_available(res_id, time_slot):
            if not expected_users or expected_users == '' or int(expected_users) <= res_info['capacity']:
                alternatives.append({'resource': res_id, 'time_slot': time_slot, 'type': 'resource'})
    
    return alternatives

def priority_activity_selection(new_booking):
    """Priority activity selection algorithm"""
    resource_id = new_booking['resource']
    time_slot = new_booking['time_slot']
    
    # Check if slot is available
    if is_slot_available(resource_id, time_slot):
        return {'approved': True, 'message': 'Booking approved!'}
    
    # Find conflicting booking
    conflicting_booking = None
    for booking in bookings:
        if (booking['resource'] == resource_id and 
            booking['time_slot'] == time_slot and 
            booking['status'] == 'approved'):
            conflicting_booking = booking
            break
    
    # Check priority override (only if admin approved)
    if new_booking['is_priority'] and new_booking['priority_approved']:
        if not conflicting_booking['is_priority']:
            # Override existing booking
            conflicting_booking['status'] = 'overridden'
            return {'approved': True, 'message': 'Booking approved! Previous booking overridden due to higher priority.'}
    
    # Find alternatives
    alternatives = find_alternative(resource_id, time_slot, new_booking.get('expected_users'))
    if alternatives:
        alt_msgs = []
        for alt in alternatives[:3]:  # Show max 3 alternatives
            if alt['type'] == 'time':
                alt_msgs.append(f"Same resource at {alt['time_slot']}")
            else:
                alt_msgs.append(f"{resources[alt['resource']]['name']} at {alt['time_slot']}")
        
        return {'approved': False, 'message': f"Slot unavailable. Alternatives: {'; '.join(alt_msgs)}"}
    
    return {'approved': False, 'message': 'No alternatives available.'}

def submit_booking():
    """Submit a booking request"""
    if not current_user:
        print("Please login first")
        return
    
    print("\n=== SUBMIT BOOKING ===")
    
    # Display resources
    display_resources()
    resource_id = input("Enter Resource ID: ").lower()
    
    if resource_id not in resources:
        print("Invalid resource ID")
        return
    
    # Display time slots
    display_time_slots()
    try:
        slot_choice = int(input("Enter time slot number: ")) - 1
        if slot_choice < 0 or slot_choice >= len(time_slots):
            print("Invalid time slot")
            return
        time_slot = time_slots[slot_choice]
    except:
        print("Invalid input")
        return
    
    purpose = input("Enter purpose: ")
    expected_users = input("Enter expected number of users (optional): ")
    
    # Priority flag
    is_priority = input("Is this a priority request? (y/n): ").lower() == 'y'
    priority_reason = ""
    priority_approved = False
    
    if is_priority:
        priority_reason = input("Please explain why this is a priority request: ")
    
    # Check capacity
    if not check_capacity(resource_id, expected_users):
        print(f"Capacity exceeded. Max capacity: {resources[resource_id]['capacity']}")
        return
    
    # Check daily limit
    if not check_daily_limit(current_user['id']):
        print("Daily booking limit reached (2 hours maximum)")
        return
    
    # Handle priority requests
    if is_priority:
        if current_user['type'] == 'admin':
            priority_approved = True
            print("Priority request auto-approved (Admin user)")
        else:
            # Add to pending priority requests
            priority_request = {
                'id': len(pending_priority_requests) + 1,
                'user_id': current_user['id'],
                'user_name': current_user['name'],
                'resource': resource_id,
                'time_slot': time_slot,
                'purpose': purpose,
                'expected_users': expected_users or '1',
                'priority_reason': priority_reason
            }
            pending_priority_requests.append(priority_request)
            print("Priority request submitted for admin approval")
            return
    
    # Create booking
    booking = {
        'id': len(bookings) + 1,
        'user_id': current_user['id'],
        'user_name': current_user['name'],
        'resource': resource_id,
        'time_slot': time_slot,
        'purpose': purpose,
        'expected_users': expected_users or '1',
        'is_priority': is_priority,
        'priority_reason': priority_reason,
        'priority_approved': priority_approved,
        'status': 'pending'
    }
    
    # Apply priority selection algorithm
    result = priority_activity_selection(booking)
    
    if result['approved']:
        booking['status'] = 'approved'
        bookings.append(booking)
        print(f"SUCCESS: {result['message']}")
    else:
        print(f"REJECTED: {result['message']}")

def cancel_booking():
    """Cancel a booking"""
    if not current_user:
        print("Please login first")
        return
    
    print("\n=== CANCEL BOOKING ===")
    user_bookings = [b for b in bookings if b['user_id'] == current_user['id'] and b['status'] == 'approved']
    
    if not user_bookings:
        print("No bookings to cancel")
        return
    
    print("Your bookings:")
    for i, booking in enumerate(user_bookings, 1):
        print(f"{i}. {resources[booking['resource']]['name']} at {booking['time_slot']}")
    
    try:
        choice = int(input("Enter booking number to cancel: ")) - 1
        if 0 <= choice < len(user_bookings):
            booking_to_cancel = user_bookings[choice]
            bookings.remove(booking_to_cancel)
            print("Booking cancelled successfully")
        else:
            print("Invalid choice")
    except:
        print("Invalid input")

def admin_panel():
    """Admin panel for managing priority requests"""
    if not current_user or current_user['type'] != 'admin':
        print("Access denied. Admin only.")
        return
    
    print("\n=== ADMIN PANEL ===")
    
    if not pending_priority_requests:
        print("No pending priority requests")
        return
    
    print("Pending Priority Requests:")
    for i, request in enumerate(pending_priority_requests, 1):
        print(f"{i}. User: {request['user_name']} ({request['user_id']})")
        print(f"   Resource: {resources[request['resource']]['name']}")
        print(f"   Time: {request['time_slot']}")
        print(f"   Purpose: {request['purpose']}")
        print(f"   Expected Users: {request['expected_users']}")
        print(f"   Priority Reason: {request['priority_reason']}")
        print("-" * 30)
    
    try:
        choice = int(input("Enter request number to process: ")) - 1
        if 0 <= choice < len(pending_priority_requests):
            request = pending_priority_requests[choice]
            decision = input("Approve request? (y/n): ").lower()
            
            if decision == 'y':
                # Check if slot is occupied
                conflicting_booking = None
                for booking in bookings:
                    if (booking['resource'] == request['resource'] and 
                        booking['time_slot'] == request['time_slot'] and 
                        booking['status'] == 'approved'):
                        conflicting_booking = booking
                        break
                
                # Create approved priority booking
                new_booking = {
                    'id': len(bookings) + 1,
                    'user_id': request['user_id'],
                    'user_name': request['user_name'],
                    'resource': request['resource'],
                    'time_slot': request['time_slot'],
                    'purpose': request['purpose'],
                    'expected_users': request['expected_users'],
                    'is_priority': True,
                    'priority_approved': True,
                    'status': 'approved'
                }
                
                if conflicting_booking:
                    # Override the existing booking
                    conflicting_booking['status'] = 'overridden'
                    bookings.append(new_booking)
                    print(f"Priority request approved!")
                    print(f"Previous booking by {conflicting_booking['user_name']} has been overridden.")
                    print(f"Affected user: {conflicting_booking['user_name']} ({conflicting_booking['user_id']})")
                else:
                    # No conflict, just add the booking
                    bookings.append(new_booking)
                    print("Priority request approved! No conflicts found.")
            else:
                print("Priority request rejected")
            
            # Remove from pending
            pending_priority_requests.remove(request)
        else:
            print("Invalid choice")
    except:
        print("Invalid input")

def main_menu():
    """Main menu system"""
    while True:
        print("\n=== BOOKING SYSTEM MENU ===")
        if current_user:
            print(f"Logged in as: {current_user['name']} ({current_user['type'].title()})")
            print("1. View Resources")
            print("2. View Current Bookings")
            print("3. Submit Booking")
            print("4. Cancel Booking")
            if current_user['type'] == 'admin':
                print("5. Admin Panel")
            print("9. Logout")
        else:
            print("1. Login")
        
        print("0. Exit")
        
        try:
            choice = int(input("Enter choice: "))
            
            if not current_user:
                if choice == 1:
                    login()
                elif choice == 0:
                    break
                else:
                    print("Please login first")
            else:
                if choice == 1:
                    display_resources()
                elif choice == 2:
                    display_current_bookings()
                elif choice == 3:
                    submit_booking()
                elif choice == 4:
                    cancel_booking()
                elif choice == 5 and current_user['type'] == 'admin':
                    admin_panel()
                elif choice == 9:
                    logout()
                elif choice == 0:
                    break
                else:
                    print("Invalid choice")
        except:
            print("Invalid input")

if __name__ == "__main__":
    print("Welcome to KPM Resource Booking System")
    main_menu()