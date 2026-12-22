class NvidiaLab:

    def __init__(self):
        self.name = "STARCORE NVIDIA AI LABORATORY"

    def overview(self):
        return """
STARCORE NVIDIA AI LABORATORY
=============================

1. CUDA GPU COMPUTING
2. NVIDIA JETSON EDGE AI
3. ISAAC ROBOTICS
4. AI SUPERCOMPUTING
5. LOCAL AI MODEL ACCELERATION

MISSION:
Explore NVIDIA technology and its applications
in artificial intelligence, robotics and computing.

ACCESSIBILITY:
Educational resources and free software first.
No paid hardware dependencies.
"""

    def run(self, command="overview"):
        if command.lower() in ("overview", "nvidia"):
            return self.overview()

        return "Unknown NVIDIA laboratory command."
