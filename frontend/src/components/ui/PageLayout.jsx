import Navbar from "../Navbar/Navbar";

function PageLayout({ children, wide = false }) {
    return (
        <div className="min-h-screen bg-white text-gray-900">
            <Navbar />
            <main className={`mx-auto w-full px-4 py-8 sm:px-6 ${wide ? "max-w-7xl" : "max-w-6xl"}`}>
                {children}
            </main>
        </div>
    );
}

export default PageLayout;
