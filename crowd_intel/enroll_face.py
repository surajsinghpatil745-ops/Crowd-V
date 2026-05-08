"""
Face Enrollment Utility
Simple script to enroll faces into the database
"""
import sys
import os
from pathlib import Path

# Add modules to path
sys.path.insert(0, str(Path(__file__).parent))

from modules.face_engine import FaceRecognitionEngine, FACE_RECOGNITION_AVAILABLE


def print_banner():
    """Print banner"""
    print("=" * 60)
    print("FACE ENROLLMENT UTILITY")
    print("=" * 60)
    print()


def enroll_interactive():
    """Interactive face enrollment"""
    print_banner()
    
    if not FACE_RECOGNITION_AVAILABLE:
        print("❌ face_recognition library not installed!")
        print()
        print("Install with:")
        print("  pip install face-recognition")
        print()
        print("Note: May require cmake and dlib:")
        print("  pip install cmake")
        print("  pip install dlib")
        print("  pip install face-recognition")
        return
    
    # Initialize engine
    engine = FaceRecognitionEngine()
    
    print("Face Enrollment System")
    print()
    
    while True:
        print("-" * 60)
        print("Options:")
        print("  1. Enroll new face")
        print("  2. List enrolled faces")
        print("  3. View statistics")
        print("  4. Exit")
        print("-" * 60)
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == "1":
            enroll_face(engine)
        elif choice == "2":
            list_faces(engine)
        elif choice == "3":
            show_statistics(engine)
        elif choice == "4":
            print("\nGoodbye!")
            break
        else:
            print("Invalid option. Please try again.")


def enroll_face(engine):
    """Enroll a single face"""
    print("\n" + "=" * 60)
    print("ENROLL NEW FACE")
    print("=" * 60)
    
    # Get image path
    image_path = input("\nImage path: ").strip()
    
    if not os.path.exists(image_path):
        print(f"❌ File not found: {image_path}")
        return
    
    # Get name
    name = input("Person name: ").strip()
    if not name:
        print("❌ Name is required")
        return
    
    # Get category
    print("\nCategory:")
    print("  1. Missing")
    print("  2. Wanted")
    print("  3. VIP")
    category_choice = input("Select category (1-3): ").strip()
    
    category_map = {'1': 'missing', '2': 'wanted', '3': 'vip'}
    category = category_map.get(category_choice)
    
    if not category:
        print("❌ Invalid category")
        return
    
    # Get description
    description = input("Description (optional): ").strip() or None
    
    # Get metadata
    metadata = {}
    if category == 'wanted':
        crime = input("Crime (optional): ").strip()
        if crime:
            metadata['crime'] = crime
        danger = input("Danger level (low/medium/high, optional): ").strip()
        if danger:
            metadata['danger_level'] = danger
    elif category == 'missing':
        last_seen = input("Last seen location (optional): ").strip()
        if last_seen:
            metadata['last_seen'] = last_seen
        age = input("Age (optional): ").strip()
        if age:
            metadata['age'] = age
    elif category == 'vip':
        organization = input("Organization (optional): ").strip()
        if organization:
            metadata['organization'] = organization
        clearance = input("Clearance level (optional): ").strip()
        if clearance:
            metadata['clearance'] = clearance
    
    # Enroll
    print("\nEnrolling face...")
    person_id = engine.enroll_face(image_path, name, category, description, metadata or None)
    
    if person_id:
        print(f"\n✅ Successfully enrolled: {name} (ID: {person_id})")
        print(f"   Category: {category.upper()}")
    else:
        print("\n❌ Failed to enroll face")
        print("   Make sure the image contains a clear, front-facing face")


def list_faces(engine):
    """List all enrolled faces"""
    print("\n" + "=" * 60)
    print("ENROLLED FACES")
    print("=" * 60)
    
    persons = engine.db.get_all_persons()
    
    if not persons:
        print("\nNo faces enrolled yet")
        return
    
    # Group by category
    by_category = {'missing': [], 'wanted': [], 'vip': []}
    for person in persons:
        category = person['category']
        if category in by_category:
            by_category[category].append(person)
    
    # Display
    for category, persons_list in by_category.items():
        if persons_list:
            emoji = {'missing': '🔍', 'wanted': '🚨', 'vip': '⭐'}
            print(f"\n{emoji[category]} {category.upper()} ({len(persons_list)})")
            print("-" * 60)
            for person in persons_list:
                print(f"  ID: {person['id']}")
                print(f"  Name: {person['name']}")
                if person['description']:
                    print(f"  Description: {person['description']}")
                if person['metadata']:
                    print(f"  Metadata: {person['metadata']}")
                print()


def show_statistics(engine):
    """Show statistics"""
    print("\n" + "=" * 60)
    print("STATISTICS")
    print("=" * 60)
    
    stats = engine.get_statistics()
    db_stats = stats['database']
    
    print(f"\nKnown Faces: {stats['known_faces']}")
    print(f"Total Persons: {db_stats['total_persons']}")
    
    if db_stats['by_category']:
        print("\nBy Category:")
        for category, count in db_stats['by_category'].items():
            emoji = {'missing': '🔍', 'wanted': '🚨', 'vip': '⭐'}
            print(f"  {emoji.get(category, '👤')} {category.upper()}: {count}")
    
    print(f"\nTotal Detections: {db_stats['total_detections']}")
    print(f"Recent Detections (24h): {db_stats['recent_detections_24h']}")
    
    if stats['total_detections'] > 0:
        print("\nSession Detections:")
        for category, count in stats['by_category'].items():
            print(f"  {category}: {count}")


def enroll_from_args():
    """Enroll face from command line arguments"""
    if len(sys.argv) < 4:
        print("Usage: python enroll_face.py <image_path> <name> <category> [description]")
        print()
        print("Categories: missing, wanted, vip")
        print()
        print("Example:")
        print("  python enroll_face.py photo.jpg \"John Doe\" wanted \"Robbery suspect\"")
        return
    
    if not FACE_RECOGNITION_AVAILABLE:
        print("❌ face_recognition library not installed!")
        print("Install with: pip install face-recognition")
        return
    
    image_path = sys.argv[1]
    name = sys.argv[2]
    category = sys.argv[3].lower()
    description = sys.argv[4] if len(sys.argv) > 4 else None
    
    if category not in ['missing', 'wanted', 'vip']:
        print(f"❌ Invalid category: {category}")
        print("Valid categories: missing, wanted, vip")
        return
    
    if not os.path.exists(image_path):
        print(f"❌ File not found: {image_path}")
        return
    
    # Enroll
    engine = FaceRecognitionEngine()
    print(f"Enrolling: {name} ({category})...")
    
    person_id = engine.enroll_face(image_path, name, category, description)
    
    if person_id:
        print(f"✅ Successfully enrolled: {name} (ID: {person_id})")
    else:
        print("❌ Failed to enroll face")


def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        # Command line mode
        enroll_from_args()
    else:
        # Interactive mode
        enroll_interactive()


if __name__ == "__main__":
    main()
