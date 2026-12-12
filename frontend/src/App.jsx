
import React, { useState } from "react";

function App() {

    const [form, setForm] = useState({
        name: "",
        email: "",
        movie: "",
        date: "",
        time: "",
        seat: ""
    });

    const [status, setStatus] = useState("");

    const [loading, setLoading] = useState(false);


    // HANDLE INPUT CHANGES

    const handleChange = (e) => {

        setForm({
            ...form,
            [e.target.name]: e.target.value
        });

    };


    // SUBMIT BOOKING DETAILS

    const handleSubmit = async (e) => {

        e.preventDefault();

        setLoading(true);
        setStatus("");

        try {

            const response = await fetch(
                "`${import.meta.env.VITE_API_URL}/send-ticket`",
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify(form)
                }
            );

            const data = await response.json();

            if (response.ok) {

                setStatus(
                    "Booking confirmation email sent successfully!"
                );

                setForm({
                    name: "",
                    email: "",
                    movie: "",
                    date: "",
                    time: "",
                    seat: ""
                });

            } else {

                setStatus(
                    data.error || "Unable to send confirmation email."
                );

            }

        } catch (error) {

            setStatus(
                "Server connection failed. Please try again."
            );

        } finally {

            setLoading(false);

        }

    };


    // USER INTERFACE

    return (

        <div className="container">

            <div className="booking-card">


                {/* HEADER */}

                <div className="header">

                    <h1>GIETU Mega Auditorium</h1>

                    <p>Booking Confirmation</p>

                </div>


                {/* BOOKING FORM */}

                <form onSubmit={handleSubmit}>


                    <label>Full Name</label>

                    <input
                        type="text"
                        name="name"
                        placeholder="Enter your full name"
                        value={form.name}
                        onChange={handleChange}
                        required
                    />


                    <label>Email Address</label>

                    <input
                        type="email"
                        name="email"
                        placeholder="Enter your email address"
                        value={form.email}
                        onChange={handleChange}
                        required
                    />


                    <label>Movie Name</label>

                    <input
                        type="text"
                        name="movie"
                        placeholder="Enter movie name"
                        value={form.movie}
                        onChange={handleChange}
                        required
                    />


                    <label>Booking Date</label>

                    <input
                        type="date"
                        name="date"
                        value={form.date}
                        onChange={handleChange}
                        required
                    />


                    <label>Show Time</label>

                    <input
                        type="time"
                        name="time"
                        value={form.time}
                        onChange={handleChange}
                        required
                    />


                    <label>Seat Number</label>

                    <input
                        type="text"
                        name="seat"
                        placeholder="Example: XX5"
                        value={form.seat}
                        onChange={handleChange}
                        required
                    />


                    {/* SUBMIT BUTTON */}

                    <button
                        type="submit"
                        disabled={loading}
                    >

                        {loading
                            ? "Sending..."
                            : "Confirm Booking"
                        }

                    </button>

                </form>


                {/* STATUS MESSAGE */}

                {status && (

                    <p className="status">
                        {status}
                    </p>

                )}


                {/* FOOTER */}

                <div className="footer">

                    <p>GIET University, Gunupur</p>

                    <small>
                        Official Booking Confirmation System
                    </small>

                </div>

            </div>

        </div>

    );

}

export default App;
