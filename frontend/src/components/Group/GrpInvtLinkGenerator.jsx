import { useState } from "react"
import { useParams } from "react-router-dom"
import Input from "../ui/Input"
import Button from "../ui/Button"



function GrpInvtLinkGenerator() {
    // const
    const { group_id } = useParams();
    // const [payload, setPayload] = useState({});
    const [inviteLink, setInviteLink] = useState("");

    const handleGenerate = (requestBody) => {
        const fetchCode = async () => {
            try {
                const token = localStorage.getItem('accessToken');
                const response = await fetch(`${import.meta.env.VITE_API_URL}/groups/${group_id}/invites`, {
                    method: 'POST',
                    headers: {
                        'Authorization': `Bearer ${token}`,
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify(requestBody)
                })
                if (response.ok) {
                    const data = await response.json();
                    // the link to join the group, page redirect and such
                    setInviteLink(data)
                } else {
                    const errorData = await response.json().catch(() => null);
                    const detail = errorData?.detail;
                    alert(typeof detail === "string" ? detail : (detail ? JSON.stringify(detail) : "Error generating link"));
                }
            } catch(err) {
                console.error("Error", err)
            }
        }
        fetchCode();

    }




    return (
        <div className="invite-link-generator-container">
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
                <Input readOnly value={inviteLink} placeholder="Generate a link to share with your team" />
                <Button
                    className="sm:w-auto"
                    onClick={() => {
                        handleGenerate({ "max_uses": 7, "granted_role": "member" });
                    }}
                >
                    New Invite Link
                </Button>
            </div>
            <p className="mt-2 text-xs text-gray-500">By default invite links can only be used 7 times at most.</p>
        </div>
    )
}

export default GrpInvtLinkGenerator
