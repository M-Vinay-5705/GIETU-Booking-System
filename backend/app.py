import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from datetime import datetime

import smtplib
import os
import re
import html
import logging


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

load_dotenv()

app = Flask(__name__)

CORS(app, origins=[
    "http://localhost:5173",
    "https://gietu-booking-system.vercel.app"
])

logging.basicConfig(level=logging.INFO)

APPS_SCRIPT_URL = os.getenv("APPS_SCRIPT_URL")
APPS_SCRIPT_SECRET = os.getenv("APPS_SCRIPT_SECRET")


# --------------------------------------------------
# GENERATE HTML BOOKING CONFIRMATION EMAIL
# --------------------------------------------------

def generate_email(name, email, movie, date, time, seat):

    safe_name = html.escape(name)
    safe_movie = html.escape(movie)
    safe_date = html.escape(date)
    safe_time = html.escape(time)
    safe_seat = html.escape(seat)

    email_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
    </head>

    <body style="
        margin:0;
        padding:20px;
        background-color:#f4f4f4;
        font-family:Arial,Helvetica,sans-serif;
        color:#333;
    ">

    <div style="
        max-width:480px;
        margin:auto;
        background:#ffffff;
        border-radius:9px;
        overflow:hidden;
    ">

        <!-- HEADER -->

        <div style="
            background:linear-gradient(110deg,#1976e9,#4285ee);
            color:white;
            text-align:center;
            padding:20px 10px 16px;
        ">

            <h2 style="
                margin:0;
                font-size:20px;
                font-weight:bold;
            ">
                🎬 GIETU Mega Auditorium
            </h2>

            <p style="
                margin:9px 0 0;
                font-size:14px;
            ">
                Booking Confirmation
            </p>

        </div>


        <!-- EMAIL BODY -->

        <div style="
            padding:22px 20px 25px;
            font-size:13px;
            line-height:1.6;
        ">

            <p style="margin:12px 0 10px;">
                Dear <b>{safe_name}</b>,
            </p>

            <p style="margin:10px 0;">
                Your booking for the movie
                <b style="color:#2879db;">{safe_movie}</b>
                is confirmed!<br>
                Below are your ticket details:
            </p>


            <!-- TICKET DETAILS -->

            <div style="
                border:1px dashed #2980c9;
                border-radius:9px;
                padding:16px 12px;
                background:#fbfcff;
                margin:12px 0 16px;
            ">

                <table style="
                    width:100%;
                    border-collapse:collapse;
                    font-size:13px;
                ">

                    <tr>
                        <td style="padding:4px 0;width:30%;">
                            <b>🎥 Event:</b>
                        </td>

                        <td style="padding:4px 0;">
                            {safe_movie}
                        </td>
                    </tr>

                    <tr>
                        <td style="padding:4px 0;">
                            <b>📅 Date:</b>
                        </td>

                        <td style="padding:4px 0;">
                            {safe_date}
                        </td>
                    </tr>

                    <tr>
                        <td style="padding:4px 0;">
                            <b>🕒 Time:</b>
                        </td>

                        <td style="padding:4px 0;">
                            {safe_time}
                        </td>
                    </tr>

                    <tr>
                        <td style="padding:4px 0;">
                            <b>💺 Seat(s):</b>
                        </td>

                        <td style="padding:4px 0;">
                            <span style="
                                display:inline-block;
                                background:#1976e9;
                                color:white;
                                padding:4px 9px;
                                border-radius:5px;
                                font-weight:bold;
                            ">
                                {safe_seat}
                            </span>
                        </td>
                    </tr>

                </table>

            </div>


            <!-- INSTRUCTIONS -->

            <p style="margin:15px 0;">
                Please arrive at least
                <b>15 minutes early</b>
                for entry verification.
            </p>

            <p style="margin:10px 0 0;color:#666;">
                Enjoy the show!
            </p>

            <p style="margin:0;color:#555;">
                — <b>GIETU Auditorium Team</b>
            </p>

        </div>


        <!-- FOOTER -->

        <div style="
            background:#f2f2f2;
            text-align:center;
            padding:12px 8px;
            font-size:10px;
            color:#666;
        ">

            © 2026 GIET University, Gunupur |
            This is an automated confirmation.

        </div>

    </div>

    </body>
    </html>
    """

    return email_content


# --------------------------------------------------
# SEND BOOKING CONFIRMATION EMAIL
# --------------------------------------------------

@app.route("/send-ticket", methods=["POST"])
def send_ticket():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    movie = str(data.get("movie", "")).strip()
    raw_date = str(data.get("date", "")).strip()
    time = str(data.get("time", "")).strip()
    seat = str(data.get("seat", "")).strip()


    # VALIDATE REQUIRED FIELDS

    if not all([name, email, movie, raw_date, time, seat]):

        return jsonify({
            "error": "Please fill in all booking details."
        }), 400


    # VALIDATE EMAIL ADDRESS

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):

        return jsonify({
            "error": "Please enter a valid email address."
        }), 400


    # FORMAT DATE AS DD/MM/YYYY

    try:

        date = datetime.strptime(
            raw_date, "%Y-%m-%d"
        ).strftime("%d/%m/%Y")

    except ValueError:

        return jsonify({
            "error": "Invalid booking date."
        }), 400


    # CHECK EMAIL CONFIGURATION

    if not APPS_SCRIPT_URL or not APPS_SCRIPT_SECRET:
        app.logger.error("Google Apps Script configuration is missing.")

        return jsonify({
        "error": "Email service is not configured."
        }), 500

    # GENERATE HTML EMAIL

    email_html = generate_email(
        name,
        email,
        movie,
        date,
        time,
        seat
    )


    # CREATE EMAIL MESSAGE

    message = MIMEMultipart("alternative")

    message["Subject"] = f"Booking Confirmation - {movie}"
    message["From"] = SENDER_EMAIL
    message["To"] = email

    plain_text = f"""
    Dear {name},

    Your booking for {movie} is confirmed!

    Event: {movie}
    Date: {date}
    Time: {time}
    Seat: {seat}

    Please arrive at least 15 minutes early.

    GIETU Auditorium Team
    """

    message.attach(MIMEText(plain_text, "plain"))
    message.attach(MIMEText(email_html, "html"))


    # SEND EMAIL THROUGH GMAIL SMTP

   
    # SEND EMAIL THROUGH GOOGLE APPS SCRIPT

    try:
        payload = {
            "name": name,
            "email": email,
            "movie": movie,
            "date": raw_date,
            "time": time,
            "seat": seat,
            "token": APPS_SCRIPT_SECRET
        }

        request_data = json.dumps(payload).encode("utf-8")

        req = Request(
            APPS_SCRIPT_URL,
            data=request_data,
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urlopen(req, timeout=25) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("success"):
            raise RuntimeError(
                result.get("message", "Email sending failed")
            )

        app.logger.info("Confirmation sent to %s", email)

        return jsonify({
            "message": "Confirmation email sent successfully!"
        }), 200

    except Exception:
        app.logger.exception("Google Apps Script email delivery failed")

        return jsonify({
            "error": "Email delivery failed. Please try again."
        }), 500



# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
