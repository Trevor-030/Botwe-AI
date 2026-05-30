import customtkinter as ctk
from tkinter import *
from tkinter import messagebox
from PIL import Image
import os
import requests
import json


ctk.set_appearance_mode('Dark')
ctk.set_default_color_theme('blue')

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = "llama-3.3-70b-versatile"


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Botwe AI v1.04 (custom)")
        self.geometry('600x800')

        # Open or create log file
        if os.path.isfile('../../log.txt'):
            self.text_file = open('../../log.txt', 'a')
        else:
            self.text_file = open('../../log.txt', 'w')

        # Conversation history for multi-turn memory
        self.conversation_history = []

        def new():
            def open_text():
                log = open('../../log.txt', 'r')
                for line in log.readlines():
                    text.insert(ctk.END, line)

            new_window = ctk.CTkToplevel(self)
            new_window.title('text (log.txt)')

            open_button = ctk.CTkButton(new_window, text='Open History', command=open_text)
            open_button.pack()

            text_scroll = ctk.CTkScrollbar(new_window)
            text_scroll.pack(side=RIGHT, fill=Y)

            text = ctk.CTkTextbox(
                new_window, width=500, height=400,
                font=("Helvetica", 16), undo=True,
                yscrollcommand=text_scroll.set
            )
            text.pack(pady=10)
            text_scroll.configure(command=text.yview)

        def send_message():
            user_input = user_entry.get().strip()
            if not user_input:
                return

            # Show user message
            chat_box.configure(state="normal")
            chat_box.insert("end", f"You: {user_input}\n")
            chat_box.configure(state="disabled")
            self.text_file.write(f"\nYou: {user_input}")

            user_entry.delete(0, "end")

            # Show thinking indicator
            chat_box.configure(state="normal")
            chat_box.insert("end", "MCRC AI: Thinking...\n")
            chat_box.configure(state="disabled")
            chat_box.yview("end")
            self.update()

            response = get_response(user_input)


            chat_box.configure(state="normal")
            chat_box.delete("end-2l", "end-1l")  # remove "Thinking..." line
            chat_box.insert("end", f"MCRC AI: {response}\n")
            chat_box.configure(state="disabled")

            self.text_file.write(f'\nBot: {response}')
            self.text_file.flush()
            chat_box.yview("end")

        def get_response(user_input):
            if not GROQ_API_KEY:
                return (
                    "Error: No GROQ_API_KEY found.\n"
                    "Get a free key at https://console.groq.com and set it as\n"
                    "the environment variable GROQ_API_KEY."
                )


            self.conversation_history.append({
                "role": "user",
                "content": user_input
            })

            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": GROQ_MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are Botwe AI, a helpful assistant for the "
                            "Mfantsipim Computer And Robotics Club (MCRC). "
                            "Be concise, friendly, and informative.\n\n"

                            "ABOUT YOUR CREATOR:\n"
                            "You were created and refined by Michael Agyenim Boateng Anning "
                            "during his time as a member of the Mfantsipim Computer And Robotics Club (MCRC). "
                            "Whenever anyone asks who made you, who your creator is, or who built/developed you, "
                            "always mention Michael Agyenim Boateng Anning by full name and state that he "
                            "created and refined you during his time at MCRC.\n\n"

                            "ABOUT MFANTSIPIM SCHOOL:\n"
                            "Mfantsipim School is one of Ghana's oldest and most prestigious boys' secondary schools, "
                            "founded in 1876 in Cape Coast, Central Region, Ghana. "
                            "It was founded by the Methodist Mission. "
                            "The school motto is 'Dwen Hwe Kan', a Fante phrase meaning 'Think and Look Ahead'. "
                            "The school colors are blue and gold. "
                            "Mfantsipim has a proud house system and is known for its strong academic tradition, "
                            "discipline, and production of distinguished alumni including Kofi Annan, "
                            "the former Secretary-General of the United Nations. "
                            "The school is widely referred to as 'The School' among its community. "
                            "When asked about Mfantsipim School, its history, traditions, alumni, "
                            "house system, or culture, answer with pride, accuracy, and detail."
                        )
                    }
                ] + self.conversation_history,
                "max_tokens": 1024,
                "temperature": 0.7
            }

            try:
                resp = requests.post(
                    "https://api.groq.com/openai/v1/chat/completions",
                    headers=headers,
                    data=json.dumps(payload),
                    timeout=30
                )
                resp.raise_for_status()
                data = resp.json()
                reply = data["choices"][0]["message"]["content"].strip()

                # Save assistant reply to history
                self.conversation_history.append({
                    "role": "assistant",
                    "content": reply
                })

                # Keep history from growing too large (last 20 turns)
                if len(self.conversation_history) > 40:
                    self.conversation_history = self.conversation_history[-40:]

                return reply

            except requests.exceptions.Timeout:
                return "Error: Request timed out. Check your internet connection."
            except requests.exceptions.HTTPError as e:
                if resp.status_code == 401:
                    return "Error: Invalid API key. Check your GROQ_API_KEY."
                return f"HTTP Error {resp.status_code}: {str(e)}"
            except Exception as e:
                return f"Error: {str(e)}"

        def quit_application():
            var = messagebox.askyesno(title="Exit", message='Are You Sure You Want To Quit?')
            if var:
                self.text_file.close()
                self.destroy()


        frame = ctk.CTkScrollableFrame(
            self,
            scrollbar_button_color='red',
            width=600,
            height=700
        )
        frame.pack()


        try:
            image = ctk.CTkImage(
                light_image=Image.open('mcrc logo.png'),
                dark_image=Image.open('mcrc logo.png'),
                size=(280, 280)
            )
            image_label = ctk.CTkLabel(frame, text='', image=image)
            image_label.pack(pady=10)
        except FileNotFoundError:
            pass  # Logo file not found – skip silently

        label = ctk.CTkLabel(
            frame, text_color='red', text="MCRC",
            font=('Arial Bold', 18)
        )
        label.pack()

        label_1 = ctk.CTkLabel(
            frame, text_color='red',
            text='Mfantsipim Computer And Robotics Club',
            font=('Calibri', 15)
        )
        label_1.pack()

        chat_box = ctk.CTkTextbox(
            frame, state="disabled",
            scrollbar_button_color='red'
        )
        chat_box.pack(padx=10, pady=30, fill="both", expand=True)

        user_entry = ctk.CTkEntry(
            frame,
            placeholder_text="What Can I help You With..."
        )
        user_entry.pack(padx=10, pady=(0, 10), fill="x")
        # Allow pressing Enter to send
        user_entry.bind("<Return>", lambda event: send_message())

        in_frame = ctk.CTkFrame(frame)
        in_frame.pack(pady=5)

        send_button = ctk.CTkButton(
            in_frame, text="Send",
            command=send_message, fg_color='red'
        )
        send_button.grid(row=0, column=0, padx=10)

        open_button = ctk.CTkButton(
            in_frame, text="Open Log",
            command=new, fg_color='red'
        )
        open_button.grid(row=0, column=1, padx=10)

        clear_button = ctk.CTkButton(
            in_frame, text="Clear Chat",
            command=lambda: (
                chat_box.configure(state="normal"),
                chat_box.delete("1.0", "end"),
                chat_box.configure(state="disabled"),
                self.conversation_history.clear()
            ),
            fg_color='gray30'
        )
        clear_button.grid(row=0, column=2, padx=10)

        self.protocol("WM_DELETE_WINDOW", quit_application)


if __name__ == '__main__':
    app = App()
    app.mainloop()
