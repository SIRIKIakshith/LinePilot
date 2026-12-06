from queue_manager import QueueManager

manager = QueueManager()


def add_customer():
    name = input("Enter customer name: ")
    try:
        customer = manager.add_customer(name)
        print(f"\nWelcome, {customer['name']}!")
        print(f"Your token number is {customer['token']}")
    except ValueError as e:
        print(e)


def display_queue():
    print("\n--- CURRENT WAITING QUEUE ---")
    waiting = manager.get_waiting()

    if not waiting:
        print("No customers waiting.")
        return

    for position, customer in enumerate(waiting, start=1):
        print(f"{position}. {customer['token']} - {customer['name']}")

def call_next_customer():
    try:
        customer = manager.call_next()
        print("\nNow serving:")
        print(f"Token: {customer['token']}")
        print(f"Customer: {customer['name']}")
    except RuntimeError as e:
        print(e)


def complete_service():
    try:
        done = manager.complete_service()
        print(f"Service completed for {done['token']}.")
    except RuntimeError as e:
        print(e)
def show_stats():
    stats = manager.get_stats()
    if stats is None:
        print("No completed services yet.")
        return
    print("\n--- STATISTICS ---")
    print(f"Customers served: {stats['served']}")
    print(f"Average waiting time: {stats['avg_wait_seconds']:.1f} seconds")
    print(f"Average service time: {stats['avg_service_seconds']:.1f} seconds")

def main():
    while True:
        print("\n========== LINEPILOT ==========")
        print("1. Add customer")
        print("2. Display waiting queue")
        print("3. Call next customer")
        print("4. Complete current service")
        print("5. Show statistics")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_customer()
        elif choice == "2":
            display_queue()
        elif choice == "3":
            call_next_customer()
        elif choice == "4":
            complete_service()
        elif choice == "5":
            show_stats()
        elif choice == "6":
            print("Thank you for using LinePilot!")
            break
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()