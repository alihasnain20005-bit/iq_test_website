import sqlite3
import json
import random
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'questions.db')

def generate_sequence_question(idx):
    types = ['arithmetic_add', 'arithmetic_sub', 'geometric', 'alternating', 'squares', 'cubes', 'fibonacci_like']
    stype = random.choice(types)

    if stype == 'arithmetic_add':
        start = random.randint(1, 50)
        step = random.randint(2, 15)
        seq = [start + i * step for i in range(5)]
        ans = start + 5 * step
        opts = [ans, ans + step, ans - step, ans + random.choice([2, 3, 5])]
    elif stype == 'arithmetic_sub':
        start = random.randint(100, 300)
        step = random.randint(3, 12)
        seq = [start - i * step for i in range(5)]
        ans = start - 5 * step
        opts = [ans, ans - step, ans + step, ans - random.choice([2, 4, 6])]
    elif stype == 'geometric':
        start = random.randint(1, 10)
        ratio = random.randint(2, 4)
        seq = [start * (ratio ** i) for i in range(5)]
        ans = start * (ratio ** 5)
        opts = [ans, ans * ratio, ans + ratio * 2, ans - ratio]
    elif stype == 'alternating':
        start = random.randint(5, 30)
        s1 = random.randint(2, 6)
        s2 = random.randint(7, 12)
        seq = []
        curr = start
        for i in range(5):
            seq.append(curr)
            curr += s1 if i % 2 == 0 else s2
        ans = curr
        opts = [ans, ans + s1, ans - s2, ans + s1 + s2]
    elif stype == 'squares':
        offset = random.randint(1, 20)
        seq = [(i + offset) ** 2 for i in range(5)]
        ans = (5 + offset) ** 2
        opts = [ans, ans + 2 * (5 + offset), ans - 5, (6 + offset) ** 2]
    elif stype == 'cubes':
        offset = random.randint(1, 10)
        seq = [(i + offset) ** 3 for i in range(4)]
        ans = (4 + offset) ** 3
        opts = [ans, (5 + offset) ** 3, ans - 10, ans + 20]
    else: # fibonacci-like
        a = random.randint(1, 10)
        b = random.randint(1, 10)
        seq = [a, b]
        for _ in range(3):
            seq.append(seq[-1] + seq[-2])
        ans = seq[-1] + seq[-2]
        opts = [ans, ans + a, ans - b, ans + 3]

    seq_str = ", ".join(map(str, seq)) + ", ?"
    q_text = f"What number comes next in the sequence: {seq_str}?"

    # Shuffle options
    opts = list(set(opts))
    while len(opts) < 4:
        opts.append(ans + len(opts) * 3 + 1)
    random.shuffle(opts)

    correct_letter = ['A', 'B', 'C', 'D'][opts.index(ans)]
    option_objs = [{'id': letter, 'text': str(val)} for letter, val in zip(['A', 'B', 'C', 'D'], opts)]

    return 'sequence', q_text, json.dumps(option_objs), correct_letter

def generate_arithmetic_question(idx):
    types = ['speed_dist', 'percentage', 'ratio', 'work_rate', 'algebra']
    atype = random.choice(types)

    if atype == 'speed_dist':
        speed = random.randint(40, 100)
        hours = random.choice([2, 3, 4, 5, 2.5, 1.5])
        dist = int(speed * hours)
        q_text = f"A vehicle travels at a constant speed of {speed} km/h for {hours} hours. How far does it travel in kilometers?"
        ans = dist
        opts = [dist, dist + 20, dist - 15, int(dist * 1.2)]
    elif atype == 'percentage':
        base = random.randint(5, 50) * 10
        pct = random.choice([10, 15, 20, 25, 30, 40, 50])
        ans = int(base * (pct / 100))
        q_text = f"What is {pct}% of {base}?"
        opts = [ans, ans + 5, ans - 5, int(base * (pct + 10) / 100)]
    elif atype == 'ratio':
        r1 = random.randint(2, 5)
        r2 = random.randint(3, 7)
        unit = random.randint(5, 25)
        total = (r1 + r2) * unit
        ans = r1 * unit
        q_text = f"A total of {total} items are divided in the ratio {r1}:{r2}. How many items are in the smaller share?"
        opts = [ans, r2 * unit, total - ans + 5, ans + unit]
    elif atype == 'work_rate':
        days1 = random.choice([6, 12, 10, 15, 20])
        days2 = random.choice([6, 12, 10, 15, 20])
        rate = (1/days1) + (1/days2)
        ans = round(1 / rate, 1)
        q_text = f"Worker A can complete a task in {days1} days, and Worker B can complete it in {days2} days. Working together, how many days will it take them?"
        opts = [ans, round(ans + 1.5, 1), round(ans - 0.8, 1), round((days1 + days2) / 2, 1)]
    else: # algebra
        x = random.randint(2, 20)
        a = random.randint(2, 8)
        b = random.randint(3, 30)
        res = a * x + b
        q_text = f"If {a}x + {b} = {res}, what is the value of x?"
        ans = x
        opts = [x, x + 2, x - 1, x * 2]

    opts = list(dict.fromkeys(opts))
    while len(opts) < 4:
        opts.append(ans + len(opts) * 2)
    random.shuffle(opts)
    correct_letter = ['A', 'B', 'C', 'D'][opts.index(ans)]
    option_objs = [{'id': letter, 'text': str(val)} for letter, val in zip(['A', 'B', 'C', 'D'], opts)]
    return 'arithmetic', q_text, json.dumps(option_objs), correct_letter

def generate_logic_question(idx):
    syllogisms = [
        ("All Bloops are Razzies. All Razzies are Lazzies.", "Are all Bloops definitely Lazzies?", "Yes, absolutely", ["Yes, absolutely", "No, never", "Only sometimes", "Cannot be determined"]),
        ("No widgets are gadgets. All gadgets are gizmos.", "Can a widget be a gadget?", "No", ["No", "Yes", "Only on Tuesdays", "Always"]),
        ("If it rains, the grass is wet. The grass is not wet.", "What can we conclude?", "It did not rain", ["It did not rain", "It rained heavily", "The grass was mowed", "Cannot be determined"]),
        ("All squares are rectangles. All rectangles are polygons.", "Is every square a polygon?", "Yes", ["Yes", "No", "Only some squares", "Only in 3D space"]),
        ("Some cats are black. All black animals are nocturnal.", "Which statement must be true?", "Some cats are nocturnal", ["Some cats are nocturnal", "All cats are nocturnal", "No cats are nocturnal", "All nocturnal animals are cats"]),
        ("If X > Y and Y > Z, which of the following is true?", "X is greater than Z", "X > Z", ["X > Z", "Z > X", "X = Z", "X + Y = Z"]),
        ("Team A defeated Team B. Team B defeated Team C.", "Who is ranked lowest among the three in direct matches?", "Team C", ["Team C", "Team A", "Team B", "Cannot be determined"])
    ]
    template = random.choice(syllogisms)
    premise, question, correct_ans, choices = template
    q_text = f"{premise} {question}"
    shuffled_choices = choices.copy()
    random.shuffle(shuffled_choices)
    correct_letter = ['A', 'B', 'C', 'D'][shuffled_choices.index(correct_ans)]
    option_objs = [{'id': letter, 'text': text} for letter, text in zip(['A', 'B', 'C', 'D'], shuffled_choices)]
    return 'logic', q_text, json.dumps(option_objs), correct_letter

def generate_verbal_question(idx):
    analogies = [
        ("Architect", "Building", "Sculptor", "Statue", ["Statue", "Paint", "Canvas", "Stone"]),
        ("Doctor", "Patient", "Teacher", "Student", ["Student", "School", "Book", "Classroom"]),
        ("Glove", "Hand", "Shoe", "Foot", ["Foot", "Sock", "Leg", "Ankle"]),
        ("Thermometer", "Temperature", "Barometer", "Pressure", ["Pressure", "Humidity", "Wind", "Rain"]),
        ("Author", "Novel", "Composer", "Symphony", ["Symphony", "Piano", "Concert", "Notes"]),
        ("Expanded", "Contracted", "Accelerated", "Decelerated", ["Decelerated", "Speeded", "Moved", "Stopped"]),
        ("Benevolent", "Kind", "Audacious", "Bold", ["Bold", "Timid", "Cautious", "Polite"]),
    ]
    word_diff = [
        ("Which word does NOT belong with the others?", "Apple", ["Apple", "Carrot", "Broccoli", "Spinach"], "Apple"),
        ("Which word is an antonym of 'ephemeral'?", "Permanent", ["Permanent", "Fleeting", "Short", "Transient"], "Permanent"),
        ("Which word is a synonym of 'meticulous'?", "Thorough", ["Thorough", "Careless", "Fast", "Rough"], "Thorough"),
        ("Which word does NOT belong with the others?", "Guitar", ["Guitar", "Violin", "Cello", "Flute"], "Flute"),
    ]
    if random.random() > 0.5:
        a1, a2, b1, b2, choices = random.choice(analogies)
        q_text = f"{a1} is to {a2} as {b1} is to:"
        shuffled = choices.copy()
        random.shuffle(shuffled)
        correct_letter = ['A', 'B', 'C', 'D'][shuffled.index(b2)]
        option_objs = [{'id': letter, 'text': text} for letter, text in zip(['A', 'B', 'C', 'D'], shuffled)]
    else:
        prompt, ans, choices, correct_ans = random.choice(word_diff)
        q_text = prompt
        shuffled = choices.copy()
        random.shuffle(shuffled)
        correct_letter = ['A', 'B', 'C', 'D'][shuffled.index(correct_ans)]
        option_objs = [{'id': letter, 'text': text} for letter, text in zip(['A', 'B', 'C', 'D'], shuffled)]
    return 'verbal', q_text, json.dumps(option_objs), correct_letter

def generate_spatial_question(idx):
    rotations = [
        ("If a shape resembling 'F' is rotated 90 degrees clockwise, which direction does the top horizontal bar point?", "Right", ["Right", "Down", "Left", "Up"]),
        ("If a letter 'L' is reflected horizontally (flipped left to right) and then rotated 180 degrees, it resembles:", "An inverted mirrored L", ["An inverted mirrored L", "A standard L", "A 90 degree rotated L", "A letter T"]),
        ("How many 1x1x1 cubes are required to build a hollow 3x3x3 cube frame?", "26", ["26", "27", "20", "18"]),
        ("A unfolded cardboard net consists of 6 equal squares arranged in a cross. When folded into a 3D shape, it forms a:", "Cube", ["Cube", "Pyramid", "Tetrahedron", "Cylinder"]),
        ("If a paper with a single hole punched in the top right corner is folded in half horizontally, how many holes appear when unfolded?", "1", ["1", "2", "4", "3"]),
        ("Looking at a 3D cylinder from directly above, what 2D geometry is observed?", "Circle", ["Circle", "Rectangle", "Square", "Ellipse"])
    ]
    q_text, ans, choices = random.choice(rotations)
    shuffled = choices.copy()
    random.shuffle(shuffled)
    correct_letter = ['A', 'B', 'C', 'D'][shuffled.index(ans)]
    option_objs = [{'id': letter, 'text': text} for letter, text in zip(['A', 'B', 'C', 'D'], shuffled)]
    return 'spatial', q_text, json.dumps(option_objs), correct_letter

def generate_number_question(idx):
    n1 = random.randint(2, 9)
    n2 = random.randint(2, 9)
    op_result = n1 * n2 + (n1 + n2)
    q_text = f"In a special numerical code, {n1} ⊕ {n2} = {op_result}. Using the same rule, what is {n1+1} ⊕ {n2+1}?"
    ans = (n1+1) * (n2+1) + ((n1+1) + (n2+1))
    opts = [ans, ans + 2, ans - 3, ans + 5]
    opts = list(dict.fromkeys(opts))
    while len(opts) < 4:
        opts.append(ans + len(opts) * 4)
    random.shuffle(opts)
    correct_letter = ['A', 'B', 'C', 'D'][opts.index(ans)]
    option_objs = [{'id': letter, 'text': str(text)} for letter, text in zip(['A', 'B', 'C', 'D'], opts)]
    return 'number', q_text, json.dumps(option_objs), correct_letter

def generate_memory_question(idx):
    """Generate an ultra-hard memory question: show a digit sequence,
    then ask a derived question about one of its digits without
    revealing the digit in the question text itself."""
    digits = [random.randint(0, 9) for _ in range(8)]
    ordinals = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th"]
    mode = idx % 3
    if mode == 0:
        pos = random.randint(1, 8)
        ans = digits[pos - 1]
        q_text = f"Memorize this 8-digit sequence: {' - '.join(map(str, digits))}. What is the {ordinals[pos-1]} digit in the sequence?"
        opts = [str(ans)] + [str(d) for d in digits if d != ans][:3]
        while len(opts) < 4:
            opts.append(str(random.randint(0, 9)))
        opts = opts[:4]
        correct_letter = ['A', 'B', 'C', 'D'][opts.index(str(ans))]
    elif mode == 1:
        present = set(digits)
        candidates = [d for d in range(10) if d not in present]
        ans = candidates[0]
        q_text = f"Memorize this 8-digit sequence: {' - '.join(map(str, digits))}. Which digit is NOT present in the sequence?"
        opts = [str(d) for d in list(present)[:4]]
        while len(opts) < 4:
            opts.append(str(ans))
        opts = list(dict.fromkeys(opts))[:4]
        if str(ans) not in opts:
            opts[-1] = str(ans)
        correct_letter = ['A', 'B', 'C', 'D'][opts.index(str(ans))]
    else:
        i1, i2 = random.sample(range(8), 2)
        ans = digits[i1] + digits[i2]
        q_text = f"Memorize this 8-digit sequence: {' - '.join(map(str, digits))}. What is the sum of the {ordinals[i1]} and {ordinals[i2]} digits in the sequence?"
        opts = [str(ans)] + [str(d) for d in range(ans + 1, ans + 5)]
        while len(opts) < 4:
            opts.append(str(random.randint(0, 50)))
        opts = opts[:4]
        correct_letter = ['A', 'B', 'C', 'D'][opts.index(str(ans))]
    option_objs = [{'id': letter, 'text': text} for letter, text in zip(['A', 'B', 'C', 'D'], opts)]
    return 'memory', q_text, json.dumps(option_objs), correct_letter

def generate_general_question(idx):
    facts = [
        ("Which fundamental physical force is primarily responsible for keeping Earth in orbit around the Sun?", "Gravity", ["Gravity", "Electromagnetism", "Strong Nuclear Force", "Weak Nuclear Force"]),
        ("What gas makes up approximately 78% of the Earth's atmosphere?", "Nitrogen", ["Nitrogen", "Oxygen", "Carbon Dioxide", "Argon"]),
        ("In standard binary code, how many bits are contained in a single byte?", "8", ["8", "4", "16", "32"]),
        ("What is the speed of light in a vacuum approximately equal to?", "300,000 km/s", ["300,000 km/s", "150,000 km/s", "1,000,000 km/s", "30,000 km/s"]),
        ("Which human organ consumes the largest percentage of the body's energy at rest?", "Brain", ["Brain", "Heart", "Liver", "Kidneys"]),
        ("What is the chemical formula for pure water?", "H2O", ["H2O", "CO2", "NaCl", "O2"])
    ]
    q_text, ans, choices = random.choice(facts)
    shuffled = choices.copy()
    random.shuffle(shuffled)
    correct_letter = ['A', 'B', 'C', 'D'][shuffled.index(ans)]
    option_objs = [{'id': letter, 'text': text} for letter, text in zip(['A', 'B', 'C', 'D'], shuffled)]
    return 'general', q_text, json.dumps(option_objs), correct_letter

def populate_database(target_count=400000):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY,
            type TEXT NOT NULL,
            question TEXT NOT NULL,
            options TEXT NOT NULL,
            correct_answer TEXT NOT NULL
        )
    ''')

    cur.execute('SELECT COUNT(*) FROM questions')
    count = cur.fetchone()[0]

    if count >= target_count:
        print(f"Database already has {count} questions.")
        conn.close()
        return

    print(f"Populating database to {target_count} real questions from {count}...")

    generators = [
        generate_sequence_question,
        generate_arithmetic_question,
        generate_logic_question,
        generate_verbal_question,
        generate_spatial_question,
        generate_number_question,
        generate_memory_question,
        generate_general_question
    ]

    batch_size = 50000
    for start in range(count + 1, target_count + 1, batch_size):
        end = min(start + batch_size, target_count + 1)
        records = []
        for i in range(start, end):
            gen = generators[i % len(generators)]
            q_type, q_text, opts_json, correct = gen(i)
            records.append((i, q_type, q_text, opts_json, correct))

        cur.executemany(
            'INSERT INTO questions (id, type, question, options, correct_answer) VALUES (?, ?, ?, ?, ?)',
            records
        )
        conn.commit()
        print(f"Inserted up to ID {end - 1}...")

    conn.close()
    print("Database population completed successfully!")

if __name__ == '__main__':
    populate_database(400000)
