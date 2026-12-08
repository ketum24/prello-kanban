import { useState } from "react"
import { useParams } from "react-router-dom"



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
                    alert((errorData?.detail, "Error generating link"));             
                }
            } catch(err) {
                console.error("Error", err)
            }
        }
        fetchCode();

    }




    return (
        <div>
            <div className="invite-link-generator-container">
                <div className="invite-link-generator flex flex-row justify-between m-14 align-middle">
                    <div className="border-solid border-green-400 border width text-gray-400 bg-white min-w-20 h-4 p-5">{inviteLink}</div>
                    <button className="invite-btn bg-blue-600 p-4 rounded-xl text-white hover:cursor-pointer"
                        onClick={() => {
                            handleGenerate({ "max_uses": 7, "granted_role": "member" });
                        }}
                    >New Invite Link</button>
                    <p className="text-red-500 font-bold text-xs">By default invite links can only be used 7 times at most.</p>
                </div>
            </div>
        </div>
    )
}

export default GrpInvtLinkGenerator