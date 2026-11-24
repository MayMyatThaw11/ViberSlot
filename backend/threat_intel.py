import os
import time
import requests

from dotenv import load_dotenv
from ip_intel import get_ip_information


load_dotenv()


URL_SCAN_ENDPOINT = "https://www.virustotal.com/api/v3/urls"
ANALYSIS_ENDPOINT = "https://www.virustotal.com/api/v3/analyses/{}"


def get_default_response():

    return {
        "reputation": "Unavailable",
        "threat_category": "Unknown",
        "malicious_count": 0,
        "total_scans": 0,
        "ip_address": "Unknown",
        "country": "Unknown",
        "asn": "Unknown",
        "hosting_provider": "Unknown",
    }



def analyze_url(url):

    default = get_default_response()

    api_key = os.getenv(
        "VIRUSTOTAL_API_KEY"
    )


    try:

        if not api_key or not url:

            print(
                "Missing API key or URL"
            )

            return default



        headers = {
            "x-apikey": api_key
        }



        # ==========================
        # Submit URL
        # ==========================

        print(
            "Submitting URL to VirusTotal..."
        )


        scan_response = requests.post(

            URL_SCAN_ENDPOINT,

            headers=headers,

            data={
                "url": url
            },

            timeout=15

        )


        print(
            "Submit status:",
            scan_response.status_code
        )


        if scan_response.status_code not in (200,201):

            print(
                scan_response.text
            )

            return default



        analysis_id = (

            scan_response
            .json()
            ["data"]
            ["id"]

        )



        analysis_attributes = None



        # ==========================
        # Get Analysis Result
        # ==========================

        for attempt in range(5):

            time.sleep(2)


            response = requests.get(

                ANALYSIS_ENDPOINT.format(
                    analysis_id
                ),

                headers=headers,

                timeout=15

            )


            print(
                "Analysis status:",
                response.status_code
            )



            if response.status_code != 200:

                print(
                    response.text
                )

                return default



            data = response.json()


            analysis_attributes = (

                data
                .get("data", {})
                .get("attributes", {})

            )


            status = analysis_attributes.get(
                "status"
            )


            print(
                f"Analysis {attempt+1}/5:",
                status
            )



            if status == "completed":

                break



        if not analysis_attributes:

            return default



        stats = analysis_attributes.get(
            "stats",
            {}
        )


        malicious = stats.get(
            "malicious",
            0
        )


        total_scans = sum(

            stats.get(
                x,
                0
            )

            for x in [

                "malicious",
                "harmless",
                "undetected",
                "suspicious",
                "timeout"

            ]

        )



        # ==========================
        # Threat Category
        # ==========================

        threat_category = "Unknown"


        for result in (

            analysis_attributes
            .get("results", {})
            .values()

        ):

            if (

                result.get("category")
                ==
                "malicious"

            ):

                threat_category = result.get(
                    "result",
                    "Malicious"
                )

                break




        # ==========================
        # Extract IP Address
        # ==========================

        ip_address = "Unknown"


        resources = (

            analysis_attributes
            .get("results", {})
        )


        # fallback from resources
        for item in (

            analysis_attributes
            .get("resources", [])

        ):

            if item.get(
                "serving_ip_address"
            ):

                ip_address = item.get(
                    "serving_ip_address"
                )

                break



        # Another fallback
        if ip_address == "Unknown":

            ip_address = analysis_attributes.get(
                "serving_ip_address",
                "Unknown"
            )



        print(
            "Detected IP:",
            ip_address
        )



        # ==========================
        # IP Intelligence
        # ==========================

        ip_info = get_ip_information(
            ip_address
        )



        return {


            "reputation":

                "Malicious"
                if malicious > 0
                else "Clean",



            "threat_category":

                threat_category,



            "malicious_count":

                malicious,



            "total_scans":

                total_scans,



            "ip_address":

                ip_address,



            "country":

                ip_info.get(
                    "country",
                    "Unknown"
                ),



            "asn":

                ip_info.get(
                    "asn",
                    "Unknown"
                ),



            "hosting_provider":

                ip_info.get(
                    "hosting_provider",
                    "Unknown"
                )

        }



    except Exception as error:


        print(
            "VirusTotal Error:",
            error
        )


        return default