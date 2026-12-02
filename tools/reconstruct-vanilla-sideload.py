#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Reconstruct the exact vanilla developer candidate from its unsigned payload.

Run: python3 reconstruct-vanilla.py /path/to/delta_generator unsigned.bin output.zip
Use the pinned Android host delta_generator and its normal library environment.
Allow 1.3 GB of temporary space on the destination filesystem.
"""
import argparse
import base64
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('generator', 'unsigned', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if digest(args.unsigned) != 'b11e3a0cf942a26cfdccc3be2f70cb6ccedc34da21d6d9d36bee38b8f433f17b':
        parser.error('unsigned payload differs from the verified candidate')
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        work = Path(temp)
        for name in ('metadata.sig', 'payload.sig'):
            (work/name).write_bytes(base64.b64decode(PUBLIC_DATA[name], validate=True))
        signed = work/'signed.bin'
        subprocess.run([args.generator.resolve(), f'--in_file={args.unsigned}',
                        '--signature_size=512', f'--metadata_signature_file={work/"metadata.sig"}',
                        f'--payload_signature_file={work/"payload.sig"}', f'--out_file={signed}'], check=True)
        result = work/'candidate.zip'
        with result.open('xb') as dest, signed.open('rb') as source:
            dest.write(base64.b64decode(PUBLIC_DATA['zip-prefix.bin'], validate=True))
            shutil.copyfileobj(source, dest)
            dest.write(base64.b64decode(PUBLIC_DATA['zip-suffix.bin'], validate=True))
        if digest(result) != 'e3358d9afb7fe940dfeb2f634ee5169437fe92de49c07e88b0922265dcc83b14':
            raise ValueError('reconstructed ZIP digest mismatch')
        os.link(result, args.output)

PUBLIC_DATA = {
    'metadata.sig': (
        'bmXKLnYZ+LBqE5II2VarbNhttyjmAvVwDHhGYREwGBqxNfZD5p9VyjLjfc6dPaIeuCTUKVjecL8MR6A/ZBCkzbge'
        'XYUd5Lt1kHs8yd1sYunBqywH/NvrUnAozhmY2wYGCnGPUkqrT1aun5Gx3x6s7E1fs8iSxj13KJEEjkPtFxTKlg19'
        'vE+2tobZ+Rt4yRGZnJr/TInVI2j60pNP3CujNNyCs1upmJpUnAkjo6MNEP3lCMBcfNi6Wun4iXNk8kEg0Yclp9Y3'
        'lFhYtODtLzgq08tHh9JTb56kk7H7BGkOAgjj3tAZ2ATEdtoZHU4EhLJZXsY99dD1IipA8uL/+XK5HygR2JHNRP2I'
        'ZiTYBpwtncWkTasxVm+waCVu2Fd6rVu+olG5+s6Da0i8fQ/UjY8v1o/6YitwwkFZQLpHmeI8P3QTqiZZvh3Nsu1F'
        'Ys1/1DK3bYN19ORVTvuOsx8GR4TDSFpqdK2IZlM9J3S1r5WJJmToPdL7qsDXPd2sFE5Z2MjF5X2GKkO0gL4wFfpV'
        'gP5CZxjeAuyjXmASkOx5FQNBUnn2ViusbQGoQdqw0fA4t8JzmXIDoKk1/suF8/HZ9PzQwyKpwa87uiAc+rV9Yj06'
        'vpDCyoIRvraFR4hu0V/NRPXMrbCB1xR1yQCPtnL2ApN/0oazPtxRc2U63PC1vy5Z6U0='
    ),
    'payload.sig': (
        'aSk0F+E19hVzSIpZaHbyMnNE1X4HEjhm8Nj2V35rhd6T5uUKo9qMCe+azJusFmzOjcx88lRO9ID45j74U4fvoCal'
        'CxekysMgC4zf3g9x/EDEyqsxPWQRDyQ8CSWce35AWCZuRXBfcRt1qRkorNBYLZXyudzfNKmX613/gBma+nocK/OO'
        'tHU5gU9nMv2qw2CSU2PNgvtPqlOEZhnen/8M6J4IXKKfS/aV/qrnU0TOVL9SDEi3xHJWjtnepOi2R4qAnqNcoxHr'
        'uETTJf5aMlayTUEZ2PCU1O/la0wVk9bwc1OoFfDMvp6qnbFkccuaByAeuxeH6wILc/Po5k3zfREBoG65uW0vPdou'
        'n0Rl4I5gO3sAoIFSGmLz6SPbNjLwojImQwuxnqu8u7Q3l6kuEI9XeDwCXsBRe9aYhxfqFAnK7n0AD0yL+znS5llp'
        'M32ApVgZ4jEb7oyWi5PwoRS4zoAXFrvTlEBRCgPj5EYJCf+pd3f8pWFQpNKvtEiEhYclWea2LrsG9du77F910nQ7'
        '6ZMHgYtvQYVwUcY25bsPgcWAKtdm0wCHk1W4RUXl2Z3l+MzQDYPvkZRUjSYXgwq30j/1kBLagFOLSs/3AdrUH0Wf'
        'eTi8iXmTx6WKTLCdrRrPjwyceb0PYIEZelyMTtNDl8oLn8UveTyniQdfpnb8TlGUCMU='
    ),
    'zip-prefix.bin': (
        'UEsDBAoAAAgAAAAAITooQ+1fEgEAABIBAAAdAAoATUVUQS1JTkYvY29tL2FuZHJvaWQvbWV0YWRhdGH+ygAANdkC'
        'AAAAb3RhLXJlcXVpcmVkLWNhY2hlPTAKb3RhLXR5cGU9QUIKcG9zdC1idWlsZD1vbm4vbGluZWFnZV9qYXJ2aXMy'
        'L2phcnZpczI6MTQvQVAyQS4yNDA5MDUuMDAzL2phcnZpczIuMTQ4YTYzZGZlOTg5OnVzZXIvcmVsZWFzZS1rZXlz'
        'CnBvc3QtYnVpbGQtaW5jcmVtZW50YWw9amFydmlzMi4xNDhhNjNkZmU5ODkKcG9zdC1zZGstbGV2ZWw9MzQKcG9z'
        'dC1zZWN1cml0eS1wYXRjaC1sZXZlbD0yMDI2LTExLTAxCnBvc3QtdGltZXN0YW1wPTE3OTU2MDExMjgKcHJlLWRl'
        'dmljZT1qYXJ2aXMyClBLAwQKAAAIAAAAACE6eqma/pwAAACcAAAAIAAGAE1FVEEtSU5GL2NvbS9hbmRyb2lkL21l'
        'dGFkYXRhLnBiNdkCAAAACAEqCQoHamFydmlzMjKMAQoHamFydmlzMhJVb25uL2xpbmVhZ2VfamFydmlzMi9qYXJ2'
        'aXMyOjE0L0FQMkEuMjQwOTA1LjAwMy9qYXJ2aXMyLjE0OGE2M2RmZTk4OTp1c2VyL3JlbGVhc2Uta2V5cxoUamFy'
        'dmlzMi4xNDhhNjNkZmU5ODkg6OWa2AYqAjM0MgoyMDI2LTExLTAxUEsDBAoAAAgAAAAAITp7a0JP4YlVJeGJVSUL'
        'AAYAcGF5bG9hZC5iaW412QIAAAA='
    ),
    'zip-suffix.bin': (
        'UEsDBAoAAAgAAAAAITpYmP/VmgAAAJoAAAAWAAYAcGF5bG9hZF9wcm9wZXJ0aWVzLnR4dDXZAgAAAEZJTEVfSEFT'
        'SD0xYTRwNndEdG10a3Z2MGN4dzBWUWJvYWpkbks1Rk9wZGZBRDRMbGdxRVdvPQpGSUxFX1NJWkU9NjI2MzYyODQ5'
        'Ck1FVEFEQVRBX0hBU0g9dWNsTlNBdFhicU1qVW5KVytSZk1uREdvSEc3QU9KWUprMmF0QUsrOEFMQT0KTUVUQURB'
        'VEFfU0laRT0zODcxOQpQSwMEFAAICAgAAAAhOgAAAAAAAAAAAAAAABwAAABNRVRBLUlORi9jb20vYW5kcm9pZC9v'
        'dGFjZXJ0ZVU5E7NIDs35FZu7prgNBBM0NI0bc5jbkAHmBmOwzfXr199sslWjKiXSC56kenp//fULWdWw9R9FdX2M'
        'sAJ89U/xL8LEGEW+ogBKq8CKZVDhANyvsY1yxWxjeD5d628DLZuc2GjEK3Ri/TomuF5yCziqQcgOWO1DbU1F1QAd'
        'qGBdU29A+2PoD7ORw2yQhmTo2zRCb4z0PtPCOmeCDUHgyZUVEjIYTYV61THzOTKGq3wNNaYC7tDHjOmruwXBLyvK'
        'CscYHni1fGe1oLqZEFM2dGgiaoFgeuaKnRiGjgOh/LrGd51J7+aOUfjNmGRII+sVR2sVDOE7idCR+GpgyvgfxoRS'
        'rcaPcpuy1pI1shlHeK0q3Ji/pSjepHk4Y6GjysAJAOCwAlfwp38F42+RjlIR8nc5BC7/+vGs9ux1sS5nnb7r592i'
        'ZaeKlk++U6T34CN4G8SDaTvsRns63Zjydh2kwCX6ZBhQM1fd1XW3YbzwquIrzOq89GxSPO3eaNtwdoy6ZJ6hu7N1'
        'usy6Sub1gfSZqRKBeBgvMmu9WBUznN8ZXtTvKR92V4u70evpyjQDHLvn7xYjJ+oPrr+c39qUDUESmbZOeZA480M/'
        'jlLxfB7LXoSC2Ofo81oHXSfhF27qe0ksaRjeNdOw9E1AyO5r8+Ya5g11mLI64tXqAYd3YREXho9zugjCyB685bEc'
        'vNBnSvLNQgp/fMM98RmyC2D7d+ccC5nqz5iPP4QzulNhjGXZl6rt8rfDNSaBdFfrXjfH4wgSP+7mpQ0rI4xK+CHV'
        'pB6A1ExU9/5qncUShmWym62tEWR4NfTMO8KOa1TL/B3fH1QWLPm9ve4tshPHNr8akxkWsjSTOcbHTFXsQoxdJGwu'
        '+rQCerzZitffXRuR132HICQ5pTO5SLpU10xWKr298FIIcGGa9+iWxFtM0Q5xK7uz44H8eFnMgC2F6TzDuZicFWk3'
        'Us/YB/ndE02jnHg3t3Nn8Km3np/RmOYXIJd4I9inLdP01VGo9NAzylaDN2W0embUDZXPGq1LJ3cyZLiUZTxdbgGg'
        'T2OiZ6FiH6mfzBxR69WmkydDB/H1AG3CU2e65nHOcOxgasVnZtLZUTyjcTAEDpBH2lwDHzz+KPHicCqBKicYM1Zx'
        'a1nz973rxZnUjG+w74e3ZeN6WX8ic6lWlqsVjeBfWOL/wfB/YB84F1IGwU82qkwewJKrbqq7RpNW6ieqNwLAVkCl'
        'glo9lURzPhYndL+L2YEAUcjmTLtMb0d/XXs45fNJfPZ8HVvwW3x2XS0ujlWeqeIONd9erKdE2OH+m17y+uBC+vRb'
        'udHs3j6gOAgnzzx7D6AGRtPMjVbPYz1w7+KV0JVQTBupn8SPPRCO5CYsZ700Bm3+fbtONxtbW+ZWaKIb/SIV4yOf'
        'JqapTVl1jFNQvYv+wqEymT6X00eDxDMuIAtxYm+v6iDbGiElHrsOkl3iKg3dqTeKB+gZM4IzD+94AqB6XSJheAdK'
        't1vcmaiXYSedbRxNQTQEH6TGOdWqVbZdMVV4k5VNqnGNR1S3cB1OopHYH0Tqx33QLd8yTi4x3jfq1SrDBQ8wFZUF'
        'N5KxHfMnk++OCC9UqLcKZT2vVEQxboKK7Ph8hvno9/Rg6UerEBb6vdYJ5M9c4oX0+apWhtOklM3sXJHplFHzNMsK'
        'pHRWU0zvDzNs4sGZb8HWA9sYtYJIGJh7ElM0d7Eaqpor8RpTE69r8KXiJ3XKNsuPaUBGyYDi3Ln3gihP7I1XeQ5E'
        'Fnsm2NqVPUqVF7XgsLixTClO9L60jRC+lqfljkmO2Pm8XZdWKopAkubFzgdwFgv35FVzS/jKu+vxVtXrwyoRrD1Y'
        'zrB82pPMjOTkwqv9XBU2ZUaKi79PWhl6kqY8yl+p+qqGXUf8HofPsucv0k9TEWpsQTbfSjKEvDyRb9xMoNhKQYn/'
        'Jv6xUtWC/7bX/wJQSwcI7MduALEFAAB7BwAAUEsBAgoDCgAACAAAAAAhOihD7V8SAQAAEgEAAB0ACgAAAAAAAAAA'
        'AICBAAAAAE1FVEEtSU5GL2NvbS9hbmRyb2lkL21ldGFkYXRh/soAADXZAgAAAFBLAQIKAwoAAAgAAAAAITp6qZr+'
        'nAAAAJwAAAAgAAYAAAAAAAAAAACAgVcBAABNRVRBLUlORi9jb20vYW5kcm9pZC9tZXRhZGF0YS5wYjXZAgAAAFBL'
        'AQIKAwoAAAgAAAAAITp7a0JP4YlVJeGJVSULAAYAAAAAAAAAAACAgTcCAABwYXlsb2FkLmJpbjXZAgAAAFBLAQIK'
        'AwoAAAgAAAAAITpYmP/VmgAAAJoAAAAWAAYAAAAAAAAAAACAgUeMVSVwYXlsb2FkX3Byb3BlcnRpZXMudHh0NdkC'
        'AAAAUEsBAhQAFAAICAgAAAAhOuzHbgCxBQAAewcAABwAAAAAAAAAAAAAAAAAG41VJU1FVEEtSU5GL2NvbS9hbmRy'
        'b2lkL290YWNlcnRQSwUGAAAAAAUABQB8AQAAFpNVJTMIc2lnbmVkIGJ5IFNpZ25BcGsAMIIIFwYJKoZIhvcNAQcC'
        'oIIICDCCCAQCAQExDzANBglghkgBZQMEAgEFADALBgkqhkiG9w0BBwGgggVdMIIFWTCCA0GgAwIBAgIUAXKYOFcC'
        'MjYD6+KhuiDNO/q3WoIwDQYJKoZIhvcNAQELBQAwOzEjMCEGA1UEAwwaSmFydmlzMiBVbm9mZmljaWFsIFJlbGVh'
        'c2UxFDASBgNVBAoMC0phY2tzb24gTGFiMCAXDTI2MTEyNDAyNDg0NVoYDzIwNTQwNDExMDI0ODQ1WjA7MSMwIQYD'
        'VQQDDBpKYXJ2aXMyIFVub2ZmaWNpYWwgUmVsZWFzZTEUMBIGA1UECgwLSmFja3NvbiBMYWIwggIiMA0GCSqGSIb3'
        'DQEBAQUAA4ICDwAwggIKAoICAQCgBuvz74cuTYrEl3KvNH6J1XJ6yN1BQgWvtcy0/Sd5WDPm8z2jkIRWyaqP2fPK'
        'm9URlZmmFirgkKRRxmoH5ECTC2wQpJbqCSGXiGxm6QLhf2nVRy3havrJE/chzFJr2gZ7dLp/bjSYE8bIcX258JXa'
        '5VkKN4P1w+K2imDoknbm9o48Jd4lH6sGqbmUZWMOJ0SD65mloo9ennzvyeV78lcFtpwmJJ/DuDxEsvZN9mmsh2i3'
        '1P7FFOlhMPRLMPFkI0NkpjJU4Iy7v8v25Yc1eUVWOmSvdvz57lbCZubV0ItTLR+5bFOeAOTXQ6Y7bETrI5YtQoRq'
        'eLofflfEOR5PzRLq7/RwNXhizdzUZTYkrvjVgLVWfDt/EZhmA9iq0ksuGkN3LNM3xOGwWD25EVSMXFIQRLgvruos'
        'tFfe3/uPpXjFOZQOMuG2bLNFNGM2zodr0g3vokW7xRFtj7Fds3g5JskjW/KyyDAV/4CkM4W9HgKbBCgJjH59VAIe'
        'MMXWPZYxY01QPfk6QSAczpN2mINC2kSLQHM4NWGP/Jb3d/uyZGG0QYyMx6kL5aSw6nWoacHABfIx3nOB11KQC0az'
        'Jb0OEUs0LjJbLhi0crG1J9+RqLBDvffYqHPUA1+oZJbVCOzaTZr4hJgxJ/+LJAYKzAjZ5061h5Ic243mMGetr2ar'
        'QCSLiQIDAQABo1MwUTAdBgNVHQ4EFgQUob3CRhBGTyykl8r/GLuUyyzSxbowHwYDVR0jBBgwFoAUob3CRhBGTyyk'
        'l8r/GLuUyyzSxbowDwYDVR0TAQH/BAUwAwEB/zANBgkqhkiG9w0BAQsFAAOCAgEAhE+fi6zvQVRuvMkAUF0FO4MO'
        'faPzlKwlDqcr+8nl5hYNDuetyJEeHQNf60eXDGTOvNn9OVyAYK9SlUH/T1sCP13yjdD8m7+SM6SdAEULiiriGhro'
        'hm4sepZ1g7eqx/J+8tOmQ9RZ34NpG2FxTXxKqPOINxbRgFq1iJH9eodcqq2ihMBEQL+UgselH4FfZqtH+tGDnYeD'
        '3DIZOxpgz/jhFFCYokkD/kZRCi1kEP05AFnY27QrmsYqAAgpHW7msUCkyN46hvmy/QxooM78L7TAaL6aGgwBOR8a'
        'C5M3BM0iRLdWhjDwm+8LZOtF/JzXmJNTNL+RoXx0pjCmHImDa8CvIi9LxzrtbBXQ8DH0VJjC0NnK0W02RZFebztt'
        'mrzlyaz31djCNFDQ1qAcnc957anpgw24G9a3bOcCB1a2EcabbeFCkNieqst2mx8z4Ms7OJUOLoGeZ2DcS92eiX8g'
        'mgh4fIwY0q5JGDpEIn0+bxNTY1A/WZmFYcQXl78Bq3P5E54AWN363hRBS0EBvEe4I8x32f8q1yvji7VpvnNRoZcF'
        '3r6xKvj9eeU99rvOcmA68eR+SgrjTCsklIxghwdNfFDhSDfrDfnOqB2o/qRDKOnwC3a2o04Yun1Cml/10S0Tw0hK'
        'EVkkruoT336uFJ+qeVG3e/iug9L7cf+/sIiqAexf7CYxggJ+MIICegIBATBTMDsxIzAhBgNVBAMMGkphcnZpczIg'
        'VW5vZmZpY2lhbCBSZWxlYXNlMRQwEgYDVQQKDAtKYWNrc29uIExhYgIUAXKYOFcCMjYD6+KhuiDNO/q3WoIwDQYJ'
        'YIZIAWUDBAIBBQAwDQYJKoZIhvcNAQEBBQAEggIAntLUDaUZmk6lMDYHJPRTK0pkzfEFLzP3kQZWSQwycgurU7R1'
        'AYDfw+WZWIr0KMz3VPId+Q10tJGZDv82mSBUnSzPusYbvvxcLYqg/9GCkk0MBNFZHPE+EFg84OzbtfpYZ5G53VkX'
        '0NmysK93cubchsuS4vyj5FebHTvJlO3LuOi7VPNJwVTnS7dRyD6gbIeGCk/remRnJ/wSGf1o2WgscEoQ82evuR3/'
        '+KMQq9VKQvjjRGODr1vE/7gtMoqJ627DyJ0nvBUKs06ScwmRno87GU7/EkLpZSXhu4Bv9e1AFPjb3HMBo9LXQFMx'
        '/2Ms/XLF09CFP31rdNTCze9yGhJPKha2osJ7iXdJ6dosOt2dGaMn3JqB/A3PQLwKNiWPzRy1OrJI9xahCWfnJBq3'
        '8WfJXkqlpbWTTSKA1de2IuzYGAUjnBF6Y4ppNe+d1E7wkmbzDGGqcccENyLHDeDTrpSbxNnKxPZ2DA86mwY1D7hX'
        'FVSO40NOPIeV67FyplLXZF6aYEs1Vf1WBuy8Atwp38Lbqz7EIZvxVxYnNsFycaWuubupdIbQ8YH+uRLIF0ls6bdb'
        'PpDMxx3Ol7gB+Pg76nYQgdNqr1z+iB/mdCLN8ha19jEdUH2wMBsyDC8ERK+tRtwBZHOYPW8exsyAOEIxsSLx1nps'
        'gqK1/K51Lyl0/FK0+zghCP//Mwg='
    ),
}

if __name__ == '__main__':
    main()
