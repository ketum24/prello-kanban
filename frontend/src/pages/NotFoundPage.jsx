import { Link } from "react-router-dom"
import PageLayout from "../components/ui/PageLayout";


const NotFoundPage = () => {
    return (
        <PageLayout>
            <div className="py-24 text-center">
                <p className="text-sm font-medium text-blue-600">404</p>
                <h1 className="mt-2 text-3xl font-semibold text-gray-900">Page not found</h1>
                <p className="mt-2 text-gray-500">The page you are looking for does not exist.</p>
                <Link
                    to="/"
                    className="mt-6 inline-flex items-center justify-center rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white transition-colors hover:bg-blue-700"
                >
                    Go back home
                </Link>
            </div>
        </PageLayout>
    );
};

export default NotFoundPage;
