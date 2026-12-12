const usernamePattern = /^[A-Za-z0-9_]+$/;
const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export const validateUsername = (value) => {
    if (!value) return "Username is required.";
    if (value.length < 6) return "Username needs at least 6 characters.";
    if (value.length > 30) return "Username can be at most 30 characters.";
    if (!usernamePattern.test(value)) return "Use letters, numbers and underscores only.";
    return "";
};

export const validatePassword = (value) => {
    if (!value) return "Password is required.";
    if (value.length < 8) return "Password needs at least 8 characters.";
    if (value.length > 100) return "Password can be at most 100 characters.";
    return "";
};

export const validateEmail = (value) => {
    if (!value) return "Email is required.";
    if (!emailPattern.test(value)) return "Enter a valid email address.";
    return "";
};
