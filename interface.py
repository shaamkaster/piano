import tkinter as tk

def greet():
    # 1 usage
    output.config(text="Hello " + entry.get())

root = tk.Tk()

entry = tk.Entry(root)
entry.pack()

btn = tk.Button(root, text="ඔබපං", command=greet)
btn.pack()

output = tk.Label(root, text="Type Something and prsee ඔබපං""**")
output.pack()

root.mainloop()