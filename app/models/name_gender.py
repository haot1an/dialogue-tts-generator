"""
Common English first-name gender dictionary (~500 names).
Used to auto-assign Female/Male when a new character is detected.
"""

MALE_NAMES: set = {
    "Aaron", "Adam", "Adrian", "Alan", "Albert", "Alex", "Alexander",
    "Alfred", "Andrew", "Anthony", "Arthur", "Austin", "Ben", "Benjamin",
    "Bob", "Bobby", "Brad", "Bradley", "Brandon", "Brian", "Bruce",
    "Bryan", "Calvin", "Carl", "Carlos", "Charles", "Chris", "Christian",
    "Christopher", "Clark", "Clyde", "Colin", "Connor", "Craig", "Dale",
    "Dan", "Daniel", "Dave", "David", "Dean", "Dennis", "Derek",
    "Donald", "Doug", "Douglas", "Dylan", "Earl", "Edward", "Elijah",
    "Eric", "Ethan", "Eugene", "Evan", "Frank", "Fred", "Frederick",
    "Gary", "George", "Gerald", "Glen", "Gordon", "Grant", "Greg",
    "Gregory", "Harry", "Henry", "Howard", "Hunter", "Ian", "Isaac",
    "Jack", "Jacob", "Jake", "James", "Jason", "Jeff", "Jeffrey",
    "Jeremy", "Jerry", "Jesse", "Jim", "Joe", "Joel", "John",
    "Jonathan", "Jordan", "Joseph", "Josh", "Joshua", "Justin", "Keith",
    "Kenneth", "Kevin", "Kyle", "Larry", "Lawrence", "Lee", "Leon",
    "Leonard", "Liam", "Logan", "Louis", "Lucas", "Luke", "Mark",
    "Martin", "Mason", "Matt", "Matthew", "Max", "Michael", "Mike",
    "Nathan", "Neil", "Nicholas", "Nick", "Noah", "Oliver", "Oscar",
    "Patrick", "Paul", "Peter", "Philip", "Phillip", "Randy", "Ray",
    "Raymond", "Richard", "Rick", "Robert", "Roger", "Ron", "Ronald",
    "Roy", "Russell", "Ryan", "Sam", "Samuel", "Scott", "Sean",
    "Simon", "Stanley", "Stephen", "Steve", "Steven", "Ted", "Thomas",
    "Tim", "Timothy", "Todd", "Tom", "Tony", "Travis", "Trevor",
    "Tyler", "Victor", "Vincent", "Walter", "Wayne", "Will", "William",
    "Zachary", "Zack",
    # common male chars in textbooks
    "Ben", "Bob", "Eric", "Tom", "Jack", "Mike", "John", "Jake",
}

FEMALE_NAMES: set = {
    "Abigail", "Alice", "Allison", "Amanda", "Amber", "Amy", "Andrea",
    "Angela", "Angelica", "Ann", "Anna", "Anne", "Ashley", "Barbara",
    "Beth", "Beverly", "Brenda", "Brooke", "Caitlin", "Carol", "Caroline",
    "Catherine", "Charlotte", "Cheryl", "Christina", "Christine", "Claire",
    "Cynthia", "Dana", "Danielle", "Deborah", "Diana", "Diane", "Dorothy",
    "Elizabeth", "Ellen", "Emily", "Emma", "Eva", "Evelyn", "Faith",
    "Frances", "Gloria", "Grace", "Hannah", "Helen", "Holly", "Hope",
    "Isabel", "Isabella", "Jackie", "Janet", "Jennifer", "Jessica",
    "Joan", "Julia", "Julie", "Karen", "Kate", "Katherine", "Kathleen",
    "Katie", "Kelly", "Kim", "Kimberly", "Kristen", "Laura", "Lauren",
    "Lily", "Linda", "Lisa", "Lori", "Lucy", "Madison", "Margaret",
    "Maria", "Marie", "Mary", "Megan", "Melissa", "Michelle", "Mia",
    "Monica", "Nancy", "Natalie", "Nicole", "Nina", "Olivia", "Pamela",
    "Patricia", "Paula", "Peggy", "Penny", "Rachel", "Rebecca", "Robin",
    "Rose", "Ruth", "Sally", "Sandra", "Sara", "Sarah", "Sharon",
    "Shirley", "Sophia", "Stephanie", "Susan", "Taylor", "Teresa",
    "Tina", "Tracy", "Victoria", "Virginia", "Wendy", "Zoe",
    # common female chars in textbooks
    "Amy", "Lily", "Nina", "Emma", "Grace", "Claire", "Kate",
}


def guess_gender(name: str) -> str:
    """Return 'Male' or 'Female' based on first word of the name."""
    first = name.strip().split()[0].title() if name.strip() else ""
    if first in MALE_NAMES:
        return "Male"
    if first in FEMALE_NAMES:
        return "Female"
    return "Female"   # default
