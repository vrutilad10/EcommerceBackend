from passlib.context import CryptContext

pwd_cnt=CryptContext(schemes=["argon2"],deprecated="auto")

class Hash:
    def bcrypt(password:str):
        return pwd_cnt.hash(password)

    def verify(plain_password,hashed_password):
        return pwd_cnt.verify(plain_password,hashed_password)