import os

# Create a sample pyproject.toml file with the given configuration
with open("pyproject.toml", "w") as f:
    f.write("""
[tool.pylint.MASTER]
ignore-paths = [
  # Auto generated
  "^src/gen/.*$",
]
""")

# Create the directory structure and sample files
os.makedirs("src/gen", exist_ok=True)
with open("src/gen/about.py", "w") as f:
    f.write("# This is a generated file\n")

# Run pylint with the --recursive=y option
output = os.popen("pylint --recursive=y src/").read()
print(output)

print("Script completed successfully, no errors.")
