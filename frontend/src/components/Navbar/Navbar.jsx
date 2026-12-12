import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import LoginForm from '../Forms/LoginForm';
import SignupForm from '../Forms/SignupForm';
import Button from '../ui/Button';
import Modal from '../ui/Modal';

function Navbar() {
    const [showLoginForm, setShowLoginForm] = useState(false);
    const [showSignupForm, setShowSignupForm] = useState(false);
    const [isLoggedIn, setIsLoggedIn] = useState(Boolean(localStorage.getItem('accessToken')));
    const navigate = useNavigate();

    useEffect(() => {
        const syncAuth = () => setIsLoggedIn(Boolean(localStorage.getItem('accessToken')));
        window.addEventListener('auth-changed', syncAuth);
        return () => window.removeEventListener('auth-changed', syncAuth);
    }, []);

    const handleLogout = () => {
        localStorage.removeItem('accessToken');
        window.dispatchEvent(new Event('auth-changed'));
        setIsLoggedIn(false);
        navigate('/');
    };

    return (
        <>
            <header className="sticky top-0 z-30 border-b border-gray-200 bg-white/90 backdrop-blur">
                <div className="mx-auto flex h-16 w-full max-w-6xl items-center justify-between px-4 sm:px-6">
                    <div className="flex items-center gap-6">
                        <Link to="/" className="text-xl font-semibold tracking-tight text-gray-900">
                            Prello
                        </Link>
                        {isLoggedIn && (
                            <Link
                                to="/dashboard"
                                className="hidden rounded-lg px-3 py-2 text-sm font-medium text-gray-600 transition-colors hover:bg-gray-100 hover:text-gray-900 sm:block"
                            >
                                Dashboard
                            </Link>
                        )}
                    </div>

                    <div className="flex items-center gap-2">
                        {isLoggedIn ? (
                            <Button variant="secondary" size="sm" onClick={handleLogout}>
                                Log out
                            </Button>
                        ) : (
                            <>
                                <Button variant="ghost" size="sm" onClick={() => setShowLoginForm(true)}>
                                    Log in
                                </Button>
                                <Button size="sm" onClick={() => setShowSignupForm(true)}>
                                    Sign up
                                </Button>
                            </>
                        )}
                    </div>
                </div>
            </header>

            {showLoginForm && (
                <Modal title="Log in" onClose={() => setShowLoginForm(false)}>
                    <LoginForm
                        onSuccess={() => {
                            setShowLoginForm(false);
                            setIsLoggedIn(true);
                        }}
                    />
                </Modal>
            )}

            {showSignupForm && (
                <Modal title="Sign up" onClose={() => setShowSignupForm(false)}>
                    <SignupForm />
                </Modal>
            )}
        </>
    );
}

export default Navbar;
