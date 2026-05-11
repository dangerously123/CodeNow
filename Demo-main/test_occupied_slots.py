import asyncio
import aiohttp

async def test_get_occupied_slots():
    url = "http://localhost:8000/api/v1/reservations/occupied-slots"
    params = {
        "service_type": "pingpong",
        "date": "2026-04-04"
    }
    
    # 模拟token（实际测试时需要使用真实的token）
    token = "*****************************************************************************************************************************************************************************************************************************************************************************"
    
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(url, params=params, headers=headers) as response:
                print(f"Status: {response.status}")
                print(f"Headers: {dict(response.headers)}")
                
                if response.status == 200:
                    data = await response.json()
                    print(f"Response: {data}")
                    print(f"Occupied slots: {data.get('occupied_slots', [])}")
                else:
                    error = await response.text()
                    print(f"Error: {error}")
        except Exception as e:
            print(f"Exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_get_occupied_slots())