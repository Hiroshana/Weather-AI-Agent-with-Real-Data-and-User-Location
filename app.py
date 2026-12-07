from flask import Flask, render_template, request, redirect, url_for, session
from agent import agent

app = Flask(__name__)
app.secret_key = "your_secret_key"  # Replace


@app.route("/")
def home():
    if "messages" not in session:
        session["messages"] = []

    return render_template("chat.html", messages=session.get("messages", []))


@app.route("/send", methods=["POST"])
def send():

    user_message = request.form["message"]

    # Invoke the agent with the user query and a thread_id for context
    response = agent.invoke(
        {"messages": [{"role": "user", "content": user_message}]},
        {"configurable": {"thread_id": "weather-test-03"}},
    )

    print(
        "Response from agent:", response["messages"][-1].content[0]["text"]
    )  # Debugging line

    session["messages"].append({"type": "human", "content": user_message})
    session["messages"].append(
        {"type": "ai", "content": response["messages"][-1].content[0]["text"]}
    )
    session.modified = True

    return redirect(url_for("home"))


app.run(debug=True)
