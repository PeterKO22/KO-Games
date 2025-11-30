import random
import csv

def r(n):
    return random.randint(0, n)

def fmt(num):
    if isinstance(num, float):
        if num.is_integer():
            return str(int(num))
        return "{:.1f}".format(num)
    return str(num)

def generate_options(ans, difficulty):
    opts = {ans}
    while len(opts) < 4:
        if difficulty == 'low':
            diff = random.randint(1, 10)
            fake = ans + (diff if random.random() > 0.5 else -diff)
            fake = int(fake)
        else:
            diff = random.uniform(1, 10)
            fake = ans + (diff if random.random() > 0.5 else -diff)
            fake = round(fake, 1)
        
        if isinstance(fake, float) and fake.is_integer():
            fake = int(fake)
            
        if fake != ans:
            opts.add(fake)
    
    # Return sorted list of strings to ensure consistency
    return [fmt(x) for x in list(opts)]

def gen_low():
    op = random.choice(['+', '-'])
    a = r(100)
    b = r(100)
    if op == '+':
        ans = a + b
        q = f"{a} + {b} = ?"
    else:
        if a < b: a, b = b, a
        ans = a - b
        q = f"{a} - {b} = ?"
    return q, ans

def gen_mid():
    is_decimal = random.random() > 0.5
    op = random.choice(['+', '-', '*', '/'])
    
    a_val = random.uniform(0, 100) if is_decimal else r(100)
    b_val = random.uniform(0, 100) if is_decimal else r(100)
    
    if is_decimal:
        a_val = float("{:.1f}".format(a_val))
        b_val = float("{:.1f}".format(b_val))
    else:
        a_val = int(a_val)
        b_val = int(b_val)

    if op == '+':
        ans = a_val + b_val
        q = f"{a_val} + {b_val} = ?"
    elif op == '-':
        if a_val < b_val: a_val, b_val = b_val, a_val
        ans = a_val - b_val
        q = f"{a_val} - {b_val} = ?"
    elif op == '*':
        if is_decimal:
            a_val = float("{:.1f}".format(random.uniform(0, 10)))
            b_val = float("{:.1f}".format(random.uniform(0, 10)))
        else:
            a_val = r(12) + 1
            b_val = r(12) + 1
        ans = a_val * b_val
        q = f"{a_val} × {b_val} = ?"
    else:
        b_val = r(9) + 2
        ans_temp = r(12) + 1
        a_val = b_val * ans_temp
        ans = float(ans_temp)
        q = f"{a_val} ÷ {b_val} = ?"

    if is_decimal or op == '*':
         ans = float("{:.1f}".format(ans))
         if ans.is_integer(): ans = int(ans)
    return q, ans

def gen_high():
    is_decimal = random.random() > 0.5
    if is_decimal:
        a = float("{:.1f}".format(random.uniform(0, 50)))
        b = float("{:.1f}".format(random.uniform(0, 20)))
        c = float("{:.1f}".format(random.uniform(0, 10)))
    else:
        a = r(100)
        b = r(50)
        c = r(20)

    pattern = random.random()
    if pattern < 0.33:
        ans = a + b - c
        q = f"{a} + {b} - {c} = ?"
    elif pattern < 0.66:
        if is_decimal:
            a = float("{:.1f}".format(random.uniform(0, 10)))
            b = float("{:.1f}".format(random.uniform(0, 10)))
        else:
            a = r(10) + 1
            b = r(10) + 1
        ans = a * b + c
        q = f"{a} × {b} + {c} = ?"
    else:
        ans = a + b + c
        q = f"{a} + {b} + {c} = ?"

    if is_decimal:
         ans = float("{:.1f}".format(ans))
         if ans.is_integer(): ans = int(ans)
    return q, ans

def main():
    filename = "KO-Games/math_questions.csv"
    # Subject is now 'math.calc' to be more specific
    SUBJECT = 'math.calc'
    
    counts = {'low': 334, 'mid': 333, 'high': 333}
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        f.write("Subject,Difficulty,Question,Answer,Opt1,Opt2,Opt3\n")
        
        for diff, count in counts.items():
            for _ in range(count):
                if diff == 'low':
                    q_text, ans_val = gen_low()
                elif diff == 'mid':
                    q_text, ans_val = gen_mid()
                else:
                    q_text, ans_val = gen_high()
                
                # Generate 4 options (1 correct + 3 distractors)
                all_opts = generate_options(ans_val, diff)
                ans_str = fmt(ans_val)
                
                # Filter out the correct answer to get distractors
                distractors = [x for x in all_opts if x != ans_str]
                
                # Fill distractors if needed (should be rare)
                while len(distractors) < 3:
                    fake = float(ans_val) + random.choice([-1, 1]) * random.randint(1, 5)
                    if diff == 'low': fake = int(fake)
                    else: fake = float("{:.1f}".format(fake))
                    f_str = fmt(fake)
                    if f_str != ans_str and f_str not in distractors:
                        distractors.append(f_str)
                
                distractors = distractors[:3]
                
                # Robust CSV formatting: Quote strings if they contain commas (though math questions usually don't)
                # But to be safe and standard:
                line = f"{SUBJECT},{diff},{q_text},{ans_str},{distractors[0]},{distractors[1]},{distractors[2]}\n"
                f.write(line)
                
    print(f"Generated 1000 questions ({SUBJECT}) into {filename}")

if __name__ == "__main__":
    main()