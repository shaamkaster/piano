import subprocess

# parent
process = subprocess.Popen(
    args=["python", "child.py"],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True
)

# send data to child
output = process.communicate("8 5 3")[0]
print("Sorted:", output)
