import { useState } from 'react';
import LoginForm from '../Forms/LoginForm';
import SignupForm from '../Forms/SignupForm';
import "./navbar.css"

function Navbar() {
    const [showLoginForm, setShowLoginForm] = useState(false);
    const [showSignupForm, setShowSignupForm] = useState(false);

    return (
        <nav className="navbar-container">
            <h1>Prello</h1>
            <a className="active" href="#home">Home</a>
            <a href="#about">About</a>

            <button className="show-login-btn" onClick={() => setShowLoginForm(true)}>Log In</button>
            {showLoginForm && (
                <div className="login-form-overlay" onClick={() => setShowLoginForm(false)}>
                    <div className="login-form-content" onClick={(e) => e.stopPropagation()}>
                        <button className="close-btn" onClick={() => setShowLoginForm(false)}>❌</button>
                        <LoginForm onSuccess={() => setShowLoginForm(false)} />
                    </div>

                </div>
            )}

            <button className="show-signup-btn" onClick={() => setShowSignupForm(true)}>Sign Up</button>
            {showSignupForm && (
                <div className="signup-form-overlay" onClick={() => setShowSignupForm(false)}>
                    <div className="signup-form-content" onClick={(e) => e.stopPropagation()}>
                        <button className="close-btn" onClick={() => setShowSignupForm(false)}>❌</button>
                        <SignupForm />
                    </div>
                </div>
            )}        
        </nav>
    )
}



export default Navbar