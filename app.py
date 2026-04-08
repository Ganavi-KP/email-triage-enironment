import gradio as gr
import random

class EmailTriageEnv:
    def __init__(self):
        self.emails = [
            ("Win money now!!!", "spam", "low", "unknown"),
            ("Claim your free gift card", "spam", "low", "unknown"),
            ("Meeting at 3 PM", "normal", "medium", "boss"),
            ("Project update attached", "normal", "medium", "team"),
            ("Server is down! Fix ASAP", "urgent", "high", "system"),
            ("Critical bug found in system", "urgent", "high", "system"),
            ("Urgent: Payment issue", "urgent", "high", "client"),
            ("Limited time offer!!!", "spam", "low", "unknown"),
            ("Team lunch tomorrow", "normal", "low", "team")
        ]
        self.current_email = None

    def reset(self):
        self.current_email = random.choice(self.emails)
        return self.state()

    def state(self):
        if self.current_email:
            return {
                "email": self.current_email[0],
                "priority": self.current_email[2],
                "sender": self.current_email[3],
                "true_label": self.current_email[1]
            }
        return {}

    def step(self, action):
        label_map = {
            0: "spam",
            1: "normal",
            2: "urgent",
            3: "escalate",
            4: "auto-reply"
        }
        correct = self.current_email[1]
        predicted = label_map[action]

        # Reward logic
        if predicted == correct:
            reward = 1.0
        elif predicted == "escalate" and correct == "urgent":
            reward = 0.8
        elif predicted == "auto-reply" and correct == "normal":
            reward = 0.7
        else:
            reward = 0.0

        result = {
            "predicted": predicted,
            "reward": reward,
            "correct": correct == predicted
        }
        return result

env = EmailTriageEnv()

def triage_email(custom_email=None):
    if custom_email:
        # Simple rule-based for custom (extend as needed)
        email_lower = custom_email.lower()
        if any(word in email_lower for word in ["win money", "free gift", "limited offer"]):
            action = 0  # spam
        elif any(word in email_lower for word in ["urgent", "critical", "down", "fix"]):
            action = 3  # escalate
        else:
            action = 1  # normal
        result = env.step(action)
        result["email"] = custom_email
        result["state"] = env.state()
        return result
    else:
        state = env.reset()
        # Dummy action for random email demo, or simple heuristic
        email_lower = state["email"].lower()
        if any(word in email_lower for word in ["win money", "free gift"]):
            action = 0
        elif "urgent" in email_lower or "critical" in email_lower:
            action = 3
        else:
            action = 1
        result = env.step(action)
        result["email"] = state["email"]
        result["state"] = state
        return result

def random_email():
    state = env.reset()
    return state["email"]

with gr.Blocks(title="Email Triage Demo") as demo:
    gr.Markdown("# Email Triage System")
    gr.Markdown("Classify emails as spam, normal, urgent, escalate, or auto-reply. See reward and accuracy.")
    
    with gr.Row():
        with gr.Column():
            email_input = gr.Textbox(label="Email Content", placeholder="Enter email text...")
            classify_btn = gr.Button("Classify Email")
        with gr.Column():
            random_btn = gr.Button("Random Email")
    
    output = gr.JSON(label="Result", show_label=True)
    
    classify_btn.click(triage_email, inputs=email_input, outputs=output)
    random_btn.click(random_email, outputs=email_input)

if __name__ == "__main__":
    demo.launch()

