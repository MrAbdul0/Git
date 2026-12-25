from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import FastAPI, HTTPException
from fastapi import Depends
import jwt
from security import create_access_token, verify_access_token, SECRET_KEY, ALGORITHM 
user_data = {
    "sub": "5",
    "username": "abdulhaqq"
} 

token = create_access_token(user_data)

verify_token = verify_access_token(token)
print(token)
print(verify_token)
try:
    verify_access_token("manu")
except ValueError as e:
    print(e)

bearer_scheme = HTTPBearer(auto_error=False)

def get_current_user (
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme)
        ):

    if credentials is None:
        raise HTTPException(
            status_code = 400,
            detail = "Not authenticated",
            headers = {"WWW-Authenticate": "Bearer"}
        )

    token  = credentials.credentials

    try:
        payload = verify_access_token(token)
        return payload
    except ValueError:
        raise HTTPException(
            status_code = 404,
            detail = "Could not validate credential",
            header = {"WWW-Authenticate": "Bearer"}
        )


  

            
    
   


        

        

        

        


       
            


          
     