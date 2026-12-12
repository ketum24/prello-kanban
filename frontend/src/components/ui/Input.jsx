function Input({ className = "", ...props }) {
    return (
        <input
            className={`w-full rounded-lg border border-gray-300 bg-white px-3 py-2 text-sm text-gray-900 placeholder:text-gray-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200 ${className}`}
            {...props}
        />
    );
}

export default Input;
