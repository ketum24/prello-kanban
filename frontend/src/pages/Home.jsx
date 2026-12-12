import { Link } from "react-router-dom";
import PageLayout from "../components/ui/PageLayout";
import Card from "../components/ui/Card";

const features = [
    { title: "Groups", description: "Bring teammates together in one place and share access." },
    { title: "Boards", description: "Turn each project into a board with columns that make sense." },
    { title: "Drag & drop", description: "Move tasks between lists and reorder work in seconds." },
];

function Home() {
    return (
        <PageLayout>
            <section className="mx-auto max-w-3xl py-16 text-center sm:py-24">
                <span className="inline-flex rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700">
                    Kanban for small teams
                </span>
                <h1 className="mt-5 text-4xl font-semibold tracking-tight text-gray-900 sm:text-5xl">
                    Organize your work with Prello
                </h1>
                <p className="mx-auto mt-4 max-w-xl text-base text-gray-600">
                    Create groups, open boards, and move tasks with a simple drag and drop flow.
                </p>
                <div className="mt-8 flex items-center justify-center gap-3">
                    <Link
                        to="/dashboard"
                        className="inline-flex items-center justify-center rounded-lg bg-blue-600 px-5 py-2.5 text-base font-medium text-white transition-colors hover:bg-blue-700"
                    >
                        Open dashboard
                    </Link>
                </div>
            </section>

            <section className="grid gap-4 sm:grid-cols-3">
                {features.map((feature) => (
                    <Card key={feature.title} className="p-6">
                        <h2 className="text-base font-semibold text-gray-900">{feature.title}</h2>
                        <p className="mt-2 text-sm text-gray-600">{feature.description}</p>
                    </Card>
                ))}
            </section>
        </PageLayout>
    );
}

export default Home;
