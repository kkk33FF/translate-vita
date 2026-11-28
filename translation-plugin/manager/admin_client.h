#ifndef VT_ADMIN_CLIENT_H
#define VT_ADMIN_CLIENT_H
typedef struct {char suffix[5];unsigned v[7];unsigned count;char keys[8][5];} AdminStatus;
int admin_request(unsigned action,const char *key,unsigned index,AdminStatus *status);
void admin_shutdown(void);
#endif
